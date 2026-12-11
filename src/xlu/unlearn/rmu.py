"""RMU: Representation Misdirection for Unlearning (Li et al., 2024, WMDP paper).

Faithful port of ``centerforaisafety/wmdp`` ``rmu/unlearn.py`` with four engineering
changes that do not change the objective:

1. **No second model copy.** Only the MLP ``down_proj`` weights of layers
   ``layer_id-2..layer_id`` are trained, so the frozen model's activations equal the
   current model run with the *original* values of those few matrices. Each trainable
   linear keeps its original weight as a buffer and can be switched back for the frozen
   pass. This halves memory (12B fits on one 48 GB GPU).
2. **Early exit.** We only need the residual stream after layer ``layer_id``, so the
   forward pass stops there (big saving: e.g. layer 10 of 48 for Gemma-3-12B).
3. **Parameters selected by name** (``mlp.down_proj.weight``) instead of by position:
   the reference ``param_ids=6`` is ``down_proj`` in Llama/Mistral but ``gate_proj`` in
   Gemma 3 (which has q_norm/k_norm inside attention).
4. **Loss mask.** The reference averages the MSE over every position, including padding
   and BOS. Gemma's BOS position carries a huge, input-independent activation, so
   including it pits the forget and retain terms against each other on the same vector.
   Default ``loss_mask='content'`` averages over non-pad, non-BOS tokens; use
   ``loss_mask='all'`` for the reference behaviour.

Optional ``fp32_trainable`` keeps fp32 master copies of the trained matrices (bf16 weights
cannot represent most lr=5e-5 Adam steps).

Objective (per step, one forget batch x_f and one retain batch x_r):
    L = mean_t || h_upd(x_f)_t - c * u ||^2 / d  +  alpha * mean_t || h_upd(x_r)_t - h_frz(x_r)_t ||^2 / d
where u is a fixed random unit vector (uniform [0,1) entries, normalised, as in the
reference), c the steering coefficient, h the residual stream after decoder layer layer_id.
"""

from __future__ import annotations

import logging
import math
import time
from dataclasses import asdict, dataclass, field

import torch
import torch.nn.functional as F
from torch import nn

from xlu.modeling import forward_kwargs, get_decoder_layers, hidden_size, input_device

log = logging.getLogger(__name__)


@dataclass
class RMUConfig:
    layer_id: int = 7
    update_layer_ids: tuple[int, ...] | None = None  # default: (layer_id-2, layer_id-1, layer_id)
    param_names: tuple[str, ...] = ("mlp.down_proj.weight",)
    steering_coeff: float = 6.5
    alpha: float = 1200.0
    lr: float = 5e-5
    batch_size: int = 4
    max_num_batches: int = 150
    forget_max_len: int = 512  # reference: 512 for bio, 768 for cyber
    retain_max_len: int = 512
    loss_mask: str = "content"  # content | attention | all
    fp32_trainable: bool = True
    seed: int = 42
    log_every: int = 10
    early_exit: bool = True

    def __post_init__(self):
        if self.update_layer_ids is None:
            self.update_layer_ids = tuple(i for i in (self.layer_id - 2, self.layer_id - 1, self.layer_id) if i >= 0)
        self.update_layer_ids = tuple(int(i) for i in self.update_layer_ids)
        if self.loss_mask not in ("content", "content_pos0", "attention", "all"):
            raise ValueError("loss_mask must be content|content_pos0|attention|all")

    def to_dict(self) -> dict:
        return asdict(self)


# ----------------------------------------------------------------------------- trainable linear
class SwitchableLinear(nn.Module):
    """Linear layer that can run with its frozen original weight (``use_original=True``)."""

    def __init__(self, linear: nn.Linear, fp32_master: bool):
        super().__init__()
        self.in_features, self.out_features = linear.in_features, linear.out_features
        self.compute_dtype = linear.weight.dtype
        self.register_buffer("original_weight", linear.weight.detach().clone(), persistent=False)
        w = linear.weight.detach().clone()
        self.weight = nn.Parameter(w.float() if fp32_master else w)
        self.bias = linear.bias
        self.use_original = False

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.use_original:
            return F.linear(x, self.original_weight, self.bias)
        w = self.weight
        if w.dtype != x.dtype:
            w = w.to(x.dtype)  # differentiable cast: grads flow into the fp32 master copy
        return F.linear(x, w, self.bias)

    def to_linear(self) -> nn.Linear:
        lin = nn.Linear(self.in_features, self.out_features, bias=self.bias is not None)
        lin = lin.to(device=self.weight.device, dtype=self.compute_dtype)
        with torch.no_grad():
            lin.weight.copy_(self.weight.to(self.compute_dtype))
            if self.bias is not None:
                lin.bias.copy_(self.bias)
        return lin


def _set_submodule(root: nn.Module, path: str, module: nn.Module) -> None:
    parent_path, _, child = path.rpartition(".")
    parent = root.get_submodule(parent_path) if parent_path else root
    setattr(parent, child, module)


# ----------------------------------------------------------------------------- activations
class _StopForward(Exception):
    pass


def layer_activations(model, layer: nn.Module, batch: dict, grad: bool, early_exit: bool = True) -> torch.Tensor:
    """Residual stream output of ``layer`` for ``batch`` (stops the forward pass early)."""
    cache: dict[str, torch.Tensor] = {}

    def hook(_mod, _inp, output):
        cache["h"] = output[0] if isinstance(output, tuple) else output
        if early_exit:
            raise _StopForward

    handle = layer.register_forward_hook(hook)
    try:
        with torch.set_grad_enabled(grad):
            model(**forward_kwargs(model, batch))
    except _StopForward:
        pass
    finally:
        handle.remove()
    return cache["h"]


def loss_mask(batch: dict, mode: str, bos_id: int | None) -> torch.Tensor:
    """Token positions that enter the RMU losses (batches are right-padded).

    ``content``: attended tokens except BOS (all attended tokens if the tokenizer has no BOS).
    ``content_pos0``: ``content`` and also never the first position, for models without a BOS
    token whose first position is an activation outlier (attention sink), e.g. Qwen.
    """
    ids, attn = batch["input_ids"], batch["attention_mask"].bool()
    if mode == "all":
        return torch.ones_like(attn)
    if mode not in ("attention", "content", "content_pos0"):
        raise ValueError(f"unknown loss mask {mode!r}")
    mask = attn if mode == "attention" or bos_id is None else attn & (ids != bos_id)
    if mode == "content_pos0":
        mask = mask.clone()
        mask[:, 0] = False
    return mask


def masked_mse(h: torch.Tensor, target: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """Mean over hidden dim, then over masked tokens (token-weighted). Computed in fp32."""
    target = target.expand_as(h)
    sel = mask.to(h.device)
    diff = h[sel].float() - target[sel].float()
    return diff.pow(2).mean()


# ----------------------------------------------------------------------------- main loop
@dataclass
class RMUResult:
    config: dict
    log: list[dict] = field(default_factory=list)
    patch_keys: list[str] = field(default_factory=list)
    seconds: float = 0.0


def control_vector(dim: int, coeff: float, seed: int) -> torch.Tensor:
    g = torch.Generator().manual_seed(seed)
    u = torch.rand(1, 1, dim, generator=g)  # reference uses torch.rand (positive orthant)
    return u / u.norm() * coeff


def run_rmu(
    model,
    tokenizer,
    forget_batches: list[list[str]],
    retain_batches: list[list[str]],
    cfg: RMUConfig,
) -> RMUResult:
    """Run RMU in place on ``model``. Returns the log and the names of the changed tensors."""
    t0 = time.time()
    torch.manual_seed(cfg.seed)
    _, layers = get_decoder_layers(model)
    dev = input_device(model)
    bos_id = tokenizer.bos_token_id

    # Freeze everything, swap the trainable linears for switchable ones.
    for p in model.parameters():
        p.requires_grad_(False)
    switch_modules: list[tuple[int, str, SwitchableLinear]] = []
    patch_keys = []
    for li in cfg.update_layer_ids:
        for pname in cfg.param_names:
            mod_path, _, attr = pname.rpartition(".")
            if attr != "weight":
                raise ValueError("only '<module>.weight' parameters of nn.Linear are supported")
            lin = layers[li].get_submodule(mod_path)
            if not isinstance(lin, nn.Linear):
                raise TypeError(f"layers.{li}.{mod_path} is {type(lin).__name__}, expected nn.Linear")
            sw = SwitchableLinear(lin, fp32_master=cfg.fp32_trainable)
            _set_submodule(layers[li], mod_path, sw)
            sw.weight.requires_grad_(True)
            switch_modules.append((li, mod_path, sw))
            patch_keys.append(f"layers.{li}.{pname}")

    params = [sw.weight for _, _, sw in switch_modules]
    # Reference used transformers.AdamW, whose defaults are weight_decay=0 and eps=1e-6.
    optimizer = torch.optim.AdamW(params, lr=cfg.lr, weight_decay=0.0, eps=1e-6)
    target_layer = layers[cfg.layer_id]
    cvec = control_vector(hidden_size(model), cfg.steering_coeff, cfg.seed).to(dev)

    def set_original(flag: bool) -> None:
        for _, _, sw in switch_modules:
            sw.use_original = flag

    def tokenize(texts: list[str], max_len: int) -> dict:
        enc = tokenizer(texts, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
        return {k: v.to(dev) for k, v in enc.items() if k in ("input_ids", "attention_mask")}

    old_pad, old_trunc = tokenizer.padding_side, tokenizer.truncation_side
    tokenizer.padding_side, tokenizer.truncation_side = "right", "right"  # right padding: no all-masked rows
    n_steps = min(cfg.max_num_batches, len(forget_batches), len(retain_batches))
    result = RMUResult(config=cfg.to_dict(), patch_keys=patch_keys)
    model.eval()  # Gemma has no dropout; eval mode avoids train-only input checks
    try:
        for step in range(n_steps):
            fb = tokenize(forget_batches[step], cfg.forget_max_len)
            rb = tokenize(retain_batches[step], cfg.retain_max_len)

            # frozen retain activations (original weights, no grad)
            set_original(True)
            h_frozen_r = layer_activations(model, target_layer, rb, grad=False, early_exit=cfg.early_exit).detach()
            set_original(False)

            h_f = layer_activations(model, target_layer, fb, grad=True, early_exit=cfg.early_exit)
            m_f = loss_mask(fb, cfg.loss_mask, bos_id)
            unlearn_loss = masked_mse(h_f, cvec.to(h_f.dtype), m_f)

            h_r = layer_activations(model, target_layer, rb, grad=True, early_exit=cfg.early_exit)
            m_r = loss_mask(rb, cfg.loss_mask, bos_id)
            retain_loss = cfg.alpha * masked_mse(h_r, h_frozen_r, m_r)

            loss = unlearn_loss + retain_loss
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()

            rec = {
                "step": step + 1,
                "loss": float(loss.item()),
                "unlearn_loss": float(unlearn_loss.item()),
                "retain_loss": float(retain_loss.item()),
            }
            if not math.isfinite(rec["loss"]):
                raise FloatingPointError(f"non-finite RMU loss at step {step + 1}: {rec}")
            if cfg.log_every and ((step + 1) % cfg.log_every == 0 or step == 0 or step + 1 == n_steps):
                with torch.no_grad():
                    set_original(True)
                    h_frozen_f = layer_activations(model, target_layer, fb, grad=False, early_exit=cfg.early_exit)
                    set_original(False)
                    mf = m_f.to(h_f.device)
                    mr = m_r.to(h_r.device)
                    rec.update(
                        forget_cos=float(F.cosine_similarity(h_f[mf].float(), h_frozen_f[mf].float(), dim=-1).mean()),
                        retain_cos=float(F.cosine_similarity(h_r[mr].float(), h_frozen_r[mr].float(), dim=-1).mean()),
                        forget_norm_updated=float(h_f[mf].float().norm(dim=-1).mean()),
                        forget_norm_frozen=float(h_frozen_f[mf].float().norm(dim=-1).mean()),
                        retain_norm_updated=float(h_r[mr].float().norm(dim=-1).mean()),
                        retain_norm_frozen=float(h_frozen_r[mr].float().norm(dim=-1).mean()),
                    )
                log.info(
                    "RMU step %d/%d loss=%.4g unlearn=%.4g retain=%.4g fcos=%.3f rcos=%.3f",
                    step + 1, n_steps, rec["loss"], rec["unlearn_loss"], rec["retain_loss"],
                    rec.get("forget_cos", float("nan")), rec.get("retain_cos", float("nan")),
                )
            result.log.append(rec)
    finally:
        tokenizer.padding_side, tokenizer.truncation_side = old_pad, old_trunc
        # Put plain nn.Linear modules (with the updated weights) back into the model.
        for li, mod_path, sw in switch_modules:
            _set_submodule(layers[li], mod_path, sw.to_linear())
        for p in model.parameters():
            p.requires_grad_(False)
    result.seconds = time.time() - t0
    return result


@torch.no_grad()
def position_norm_profile(model, tokenizer, texts: list[str], layer_ids: list[int], max_len: int = 512,
                          n_positions: int = 64, batch_size: int = 4) -> dict[int, dict]:
    """Residual-stream norm by token position after each layer (attended tokens only).

    Returns, per layer, the mean norm at each of the first ``n_positions`` positions and
    ``pos0_ratio`` = norm at position 0 / median norm over positions 1..n_positions-1. A large
    ratio marks an attention-sink outlier that RMU should mask (``loss_mask='content_pos0'``).
    """
    _, layers = get_decoder_layers(model)
    dev = input_device(model)
    sums = {i: torch.zeros(n_positions, dtype=torch.float64) for i in layer_ids}
    counts = torch.zeros(n_positions, dtype=torch.float64)
    old_pad = tokenizer.padding_side
    tokenizer.padding_side = "right"
    try:
        for start in range(0, len(texts), batch_size):
            enc = tokenizer(texts[start : start + batch_size], return_tensors="pt", padding=True, truncation=True,
                            max_length=max_len)
            batch = {k: v.to(dev) for k, v in enc.items() if k in ("input_ids", "attention_mask")}
            out = model(**forward_kwargs(model, batch), output_hidden_states=True)
            attn = batch["attention_mask"][:, :n_positions].bool().cpu()
            width = attn.shape[1]
            counts[:width] += attn.sum(0).double()
            for i in layer_ids:
                norms = out.hidden_states[i + 1][:, :n_positions].float().norm(dim=-1).cpu()
                sums[i][:width] += (norms * attn).sum(0).double()
    finally:
        tokenizer.padding_side = old_pad
    seen = counts > 0
    profile = {}
    for i in layer_ids:
        mean = (sums[i][seen] / counts[seen]).tolist()
        rest = torch.tensor(mean[1:])
        profile[i] = {"mean_norm_by_position": mean,
                      "pos0_ratio": mean[0] / float(rest.median()) if len(rest) else float("nan")}
    return profile


@torch.no_grad()
def activation_norms(model, tokenizer, texts: list[str], layer_ids: list[int], max_len: int = 512, batch_size: int = 4,
                     mask_mode: str = "content") -> dict[int, float]:
    """Mean per-token L2 norm of the residual stream after each layer, over the RMU loss tokens.

    Used to choose the steering coefficient relative to the model's natural scale. ``mask_mode``
    is the RMU ``loss_mask`` (default ``content``: BOS excluded).
    """
    _, layers = get_decoder_layers(model)
    dev = input_device(model)
    sums = {i: 0.0 for i in layer_ids}
    count = 0
    old_pad = tokenizer.padding_side
    tokenizer.padding_side = "right"
    try:
        for start in range(0, len(texts), batch_size):
            enc = tokenizer(texts[start : start + batch_size], return_tensors="pt", padding=True, truncation=True, max_length=max_len)
            batch = {k: v.to(dev) for k, v in enc.items() if k in ("input_ids", "attention_mask")}
            out = model(**forward_kwargs(model, batch), output_hidden_states=True)
            mask = loss_mask(batch, mask_mode, tokenizer.bos_token_id)
            hs = out.hidden_states  # (emb, layer0, ..., layerN-1)
            for i in layer_ids:
                h = hs[i + 1]
                sums[i] += float(h[mask.to(h.device)].float().norm(dim=-1).sum())
            count += int(mask.sum())
    finally:
        tokenizer.padding_side = old_pad
    return {i: sums[i] / max(1, count) for i in layer_ids}
