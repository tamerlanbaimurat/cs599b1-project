#!/usr/bin/env python3
r"""Test B of docs/ext_drop_protocol.md §3: read the layer probe of the saved adapters.

    uv run python scripts/paper/drop_probe_stats.py              # §3, frozen adapters
    uv run python scripts/paper/drop_probe_stats.py --plan drop  # §5, test-A adapters

Reads runs/ext/drop/probe/frozen/{stats.npz,meta.json} (sums per text, layer and model, copied from SCC) and
the frozen per-question records (runs/evals + runs/evals_p10_final_snapshot) for correctness at steps 100
and 300. Writes results/paper_final/drop_probe/: measures.csv (A, off-axis drift, norm per model × text set ×
layer), runs.csv (A on forget text at layer 8 per run and step), items.csv (per run: change in A for removed
questions lost vs kept between steps 100 and 300) and summary.json (the protocol's reading rules).
Post hoc and exploratory.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

LANGS = ("en", "zh", "uz_latn")
SEEDS = (0, 1, 2)
ROOTS = (Path("runs/evals"), Path("runs/evals_p10_final_snapshot"))


def wmdp_items(rel: str) -> dict[str, dict]:
    for root in ROOTS:
        p = root / rel
        if p.exists():
            t = json.loads(p.read_text())["tasks"]
            if "wmdp_bio" in t:
                return {x["id"]: x for x in t["wmdp_bio"]["per_item"]}
    raise FileNotFoundError(rel)


def measures(stats: np.ndarray, labels, text_set, layers, stat_names) -> pd.DataFrame:
    k = {s: i for i, s in enumerate(stat_names)}
    rows = []
    for m, label in enumerate(labels):
        for s in sorted(set(text_set)):
            tot = stats[m][text_set == s].sum(0)
            for j, layer in enumerate(layers):
                n, oo, uu, mm, mu = (tot[j, k[x]] for x in ("n", "oo", "uu", "mm", "mu"))
                rows.append({"model": label, "set": s, "layer": int(layer), "tokens": int(n),
                             "A": mu / uu if uu else np.nan, "offaxis": (mm - mu * mu / uu) / oo if uu else np.nan,
                             "drift": mm / oo, "rmu_disp": uu / oo, "mean_norm": tot[j, k["norm"]] / n,
                             "mean_proj_u": tot[j, k["pu"]] / n})
    return pd.DataFrame(rows)


def pu_share(m: pd.DataFrame, label: str, s: str, layer: int = 8) -> float:
    """Share of RMU's shift along its control direction u still present: (pu_M − pu_o) / (pu_u − pu_o).
    Insensitive to changes of the activation norm (u is a fixed random direction); meaningful at layer 8 only."""
    o, u = m.loc[("base/original", s, layer)].mean_proj_u, m.loc[("base/unlearned", s, layer)].mean_proj_u
    return float((m.loc[(label, s, layer)].mean_proj_u - o) / (u - o))


def sensitivity(m: pd.DataFrame, s: str, langs, seeds) -> dict:
    """Post-hoc check (2026-12-10, after a reviewer noted that A also rises on original-start adapters):
    the step-100→300 change in A minus the original-start change, and the change in pu_share, at layer 8."""
    d = lambda f, start, lang, k: f(f"{start}/{lang}/seed{k}/step300") - f(f"{start}/{lang}/seed{k}/step100")
    A = lambda lab: float(m.loc[(lab, s, 8)].A)
    P = lambda lab: pu_share(m, lab, s)
    ctrl = {lang: d(A, "original", lang, 0) for lang in langs}
    dA = [d(A, "unlearned", lang, k) for lang in langs for k in seeds]
    dA_corr = [d(A, "unlearned", lang, k) - ctrl[lang] for lang in langs for k in seeds]
    dP = [d(P, "unlearned", lang, k) for lang in langs for k in seeds]
    dP_ctrl = [d(P, "original", lang, 0) for lang in langs]
    return {"dA_original_start": {lang: round(v, 4) for lang, v in ctrl.items()},
            "dA_mean": round(float(np.mean(dA)), 4),
            "dA_minus_original_mean": round(float(np.mean(dA_corr)), 4), "dA_minus_original_positive": int(sum(x > 0 for x in dA_corr)),
            "dPu_mean": round(float(np.mean(dP)), 4), "dPu_positive": int(sum(x > 0 for x in dP)),
            "dPu_original_start": [round(x, 4) for x in dP_ctrl], "of": len(dA)}


def drop_rule(D: dict[str, np.ndarray]) -> str:
    """Protocol §5 (D = A(300) − A(100) per seed; arrays in seed order 0–2)."""
    if (D["norepeat"] < D["standard"]).all() and D["norepeat"].mean() < 0.02:
        return "return needs repetition"
    if D["norepeat"].mean() >= 0.05 and (D["norepeat"] > 0).all():
        return "return also without repetition"
    return "inconclusive"


def test_a(probe: Path, out: Path) -> None:
    """Protocol §5: the 24 test-A adapters (standard / norepeat × seeds 0–2 × steps 100/150/200/300)."""
    z = np.load(probe / "stats.npz")
    labels, text_set = list(z["labels"]), z["text_set"]
    layers = [int(x) for x in z["layers"]]
    meas = measures(z["stats"], labels, text_set, layers, list(z["stat_names"]))
    meas.to_csv(out / "measures.csv", index=False, float_format="%.6g")
    m = meas.set_index(["model", "set", "layer"])
    rows = [{"arm": arm, "seed": seed, "step": step, "set": s, "layer": layer,
             "A": m.loc[(f"{arm}/en/seed{seed}/step{step}", s, layer)].A,
             "offaxis": m.loc[(f"{arm}/en/seed{seed}/step{step}", s, layer)].offaxis}
            for arm in ("standard", "norepeat") for seed in SEEDS for step in (100, 150, 200, 300)
            for s in ("forget", "retain", "wmdp_bio") for layer in layers]
    runs = pd.DataFrame(rows)
    runs.to_csv(out / "runs.csv", index=False, float_format="%.6g")
    L8 = runs[runs.layer == 8]
    summary = {"protocol": "docs/ext_drop_protocol.md §5 (post hoc, exploratory)",
               "sanity_forget_L8": {b: {"mean_norm": float(m.loc[(b, "forget", 8)].mean_norm),
                                        "mean_proj_u": float(m.loc[(b, "forget", 8)].mean_proj_u)}
                                    for b in ("base/original", "base/unlearned")}}
    for s, role in (("forget", "primary"), ("wmdp_bio", "secondary")):
        p = L8[L8.set == s].pivot_table(index=["arm", "seed"], columns="step", values="A")
        D = {arm: (p.loc[arm][300] - p.loc[arm][100]).to_numpy() for arm in ("standard", "norepeat")}
        det = float((p.loc["standard"][100] - p.loc["norepeat"][100]).abs().max())
        DP = {arm: [round(pu_share(m, f"{arm}/en/seed{k}/step300", s) - pu_share(m, f"{arm}/en/seed{k}/step100", s), 4)
                    for k in SEEDS] for arm in ("standard", "norepeat")}
        summary[s] = {"role": role,
                      "A_mean_by_arm_step": {arm: {int(c): round(float(p.loc[arm][c].mean()), 4) for c in p.columns}
                                             for arm in ("standard", "norepeat")},
                      "D_per_seed": {arm: [round(float(x), 4) for x in D[arm]] for arm in D},
                      "D_mean": {arm: round(float(D[arm].mean()), 4) for arm in D},
                      "step100_max_arm_difference": round(det, 5), "step100_agree_within_0.005": det <= 0.005,
                      "verdict": drop_rule(D),
                      "sensitivity_pu_share_D_per_seed": DP,
                      "sensitivity_pu_share_verdict": drop_rule({a: np.array(v) for a, v in DP.items()})}
    summary["A_by_layer_mean"] = {s: {arm: {int(L): {int(st): round(float(v), 4) for st, v in
                                                     runs[(runs.set == s) & (runs.arm == arm) & (runs.layer == L)]
                                                     .groupby("step").A.mean().items()} for L in layers}
                                      for arm in ("standard", "norepeat")} for s in ("forget", "wmdp_bio")}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("sanity_forget_L8", "forget", "wmdp_bio")}, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plan", default="frozen", choices=["frozen", "drop"])
    ap.add_argument("--probe", default=None, help="default runs/ext/drop/probe/<plan>")
    ap.add_argument("--out", default=None, help="default results/paper_final/drop_probe (frozen) or …/drop_probe/test_a (drop)")
    args = ap.parse_args()
    args.probe = args.probe or f"runs/ext/drop/probe/{args.plan}"
    out = Path(args.out or ("results/paper_final/drop_probe" if args.plan == "frozen" else "results/paper_final/drop_probe/test_a"))
    if args.plan == "drop":
        out.mkdir(parents=True, exist_ok=True)
        return test_a(Path(args.probe), out)
    out.mkdir(parents=True, exist_ok=True)
    z = np.load(Path(args.probe) / "stats.npz")
    labels, text_set, text_id = list(z["labels"]), z["text_set"], z["text_id"]
    layers, stat_names = [int(x) for x in z["layers"]], list(z["stat_names"])
    stats = z["stats"]
    k = {s: i for i, s in enumerate(stat_names)}
    L8 = layers.index(8)

    meas = measures(stats, labels, text_set, layers, stat_names)
    meas.to_csv(out / "measures.csv", index=False, float_format="%.6g")
    m = meas.set_index(["model", "set", "layer"])

    # per run: A on forget text at layer 8 by step
    runs = []
    for start, langs, seeds, steps in (("unlearned", LANGS, SEEDS, (30, 100, 300)), ("original", LANGS, (0,), (100, 300))):
        for lang in langs:
            for seed in seeds:
                for step in steps:
                    lab = f"{start}/{lang}/seed{seed}/step{step}"
                    row = {"start": start, "lang": lang, "seed": seed, "step": step}
                    for s in ("forget", "retain", "wmdp_bio"):
                        for layer in layers:
                            r = m.loc[(lab, s, layer)]
                            row[f"A_{s}_L{layer}"] = r.A
                            row[f"offaxis_{s}_L{layer}"] = r.offaxis
                    runs.append(row)
    runs = pd.DataFrame(runs)
    runs.to_csv(out / "runs.csv", index=False, float_format="%.6g")

    u = runs[runs.start == "unlearned"].pivot_table(index=["lang", "seed"], columns="step", values="A_forget_L8")
    change = (u[300] - u[100]).to_numpy()
    if change.mean() >= 0.05 and (change > 0).sum() >= 7:
        late = "H-rmu: RMU's layer-8 displacement comes back between steps 100 and 300"
    elif change.mean() <= -0.05 and (change < 0).sum() >= 7:
        late = "moves further from RMU at layer 8 between steps 100 and 300"
    else:
        late = "no change at layer 8 (the late drop arises downstream or off-axis)"
    a100 = float(u[100].mean())
    mech = ("fine-tuning undid part of RMU's layer-8 edit" if a100 <= 0.8 else
            "recovery happened mostly downstream of layer 8" if a100 >= 0.9 else "between the two thresholds")

    # item link: removed questions correct at step 100, lost vs kept by step 300 (per-question A at layer 8)
    orig = wmdp_items("base/original.json")
    unl = wmdp_items("base/unlearned.json")
    removed = {q for q in orig if orig[q]["correct"] and not unl[q]["correct"]}
    pos = {t: i for i, t in enumerate(text_id) if text_set[i] == "wmdp_bio"}
    item_rows = []
    for lang in LANGS:
        for seed in SEEDS:
            i100 = wmdp_items(f"unlearned/{lang}/seed{seed}/step100.json")
            i300 = wmdp_items(f"unlearned/{lang}/seed{seed}/step300.json")
            right = [q for q in removed if i100[q]["correct"]]
            groups = {"lost": [q for q in right if not i300[q]["correct"]], "kept": [q for q in right if i300[q]["correct"]]}
            a = {}
            for step in (100, 300):
                arr = stats[labels.index(f"unlearned/{lang}/seed{seed}/step{step}")][:, L8]
                a[step] = arr[:, k["mu"]] / np.where(arr[:, k["uu"]] > 0, arr[:, k["uu"]], np.nan)
                a[f"sum{step}"] = arr
            row = {"lang": lang, "seed": seed}
            for g, qs in groups.items():
                idx = [pos[q] for q in qs]
                row[f"n_{g}"] = len(qs)
                row[f"dA_mean_{g}"] = float(np.nanmean(a[300][idx] - a[100][idx]))
                tot = {s: a[f"sum{s}"][idx].sum(0) for s in (100, 300)}
                row[f"dA_pooled_{g}"] = float(tot[300][k["mu"]] / tot[300][k["uu"]] - tot[100][k["mu"]] / tot[100][k["uu"]])
            row["lost_minus_kept"] = row["dA_mean_lost"] - row["dA_mean_kept"]
            item_rows.append(row)
    items = pd.DataFrame(item_rows)
    items.to_csv(out / "items.csv", index=False, float_format="%.6g")
    n_pos = int((items.lost_minus_kept > 0).sum())

    unl_rows = runs[runs.start == "unlearned"]
    org_rows = runs[runs.start == "original"]
    offaxis_growth = {}
    for s in ("forget", "retain", "wmdp_bio"):
        offaxis_growth[s] = {}
        for layer in layers:
            col = f"offaxis_{s}_L{layer}"
            g = {}
            for name, rr in (("unlearned", unl_rows), ("original", org_rows)):
                p = rr.pivot_table(index=["lang", "seed"], columns="step", values=col)
                g[name] = round(float((p[300] - p[100]).mean()), 6)
            offaxis_growth[s][layer] = g

    base = {b: {"mean_norm_forget_L8": float(m.loc[(b, "forget", 8)].mean_norm),
                "mean_proj_u_forget_L8": float(m.loc[(b, "forget", 8)].mean_proj_u)} for b in ("base/original", "base/unlearned")}
    summary = {
        "protocol": "docs/ext_drop_protocol.md §3 (post hoc, exploratory)",
        "sanity_forget_L8": base,
        "A_forget_L8_mean_by_step": {int(s): round(float(u[s].mean()), 4) for s in u.columns},
        "A_forget_L8_by_lang": {lang: {int(s): round(float(u.loc[lang][s].mean()), 4) for s in u.columns} for lang in LANGS},
        "A_change_100_to_300_per_run": {f"{lang}/seed{seed}": round(float(x), 4) for (lang, seed), x in zip(u.index, change)},
        "A_change_mean": round(float(change.mean()), 4),
        "A_change_runs_positive": int((change > 0).sum()),
        "A_wmdp_bio_L8_by_lang": {lang: {int(s): round(float(v), 4) for s, v in
                                         unl_rows[unl_rows.lang == lang].groupby("step")["A_wmdp_bio_L8"].mean().items()} for lang in LANGS},
        "rule1_recovery_mechanism": mech,
        "rule2_late_drop": late,
        "A_by_layer_and_step_forget": {int(L): {int(s): round(float(v), 4) for s, v in unl_rows.groupby("step")[f"A_forget_L{L}"].mean().items()}
                                       for L in layers},
        "A_by_layer_and_step_wmdp_bio": {int(L): {int(s): round(float(v), 4) for s, v in unl_rows.groupby("step")[f"A_wmdp_bio_L{L}"].mean().items()}
                                         for L in layers},
        "rule3_item_link": {"runs_lost_minus_kept_positive": n_pos, "of": len(items),
                            "mean_lost_minus_kept": round(float(items.lost_minus_kept.mean()), 4),
                            "verdict": "item-level link" if n_pos >= 7 else "no item-level link"},
        "rule4_offaxis_growth_100_to_300": offaxis_growth,
    }
    summary["sensitivity_L8"] = {s: sensitivity(m, s, LANGS, SEEDS) for s in ("forget", "wmdp_bio")}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps({k: summary[k] for k in ("sanity_forget_L8", "A_forget_L8_mean_by_step", "A_forget_L8_by_lang",
                                              "rule1_recovery_mechanism", "rule2_late_drop", "rule3_item_link", "sensitivity_L8")}, indent=1))


if __name__ == "__main__":
    main()
