#!/usr/bin/env python3
"""Part P of docs/ext_final_runs_protocol.md: read the Qwen layer probe and apply the reading rules.

Reads runs/ext/qwen_probe/stats.npz (sums per text, layer and model, copied from SCC). WMDP-Bio prompts are also
split into the 400 translated questions (held400, data/manifests/wmdp_bio400_ids.json) and the other 873 (sel873).
Writes results/ext_final/qwen_probe/: measures.csv (A, u-share, drift, norm per model × text set × layer),
runs.csv (per run and step at layer 8), by_step.csv (their means per language and step) and summary.json (sanity gate and rules). Post hoc and exploratory.

    uv run python scripts/paper/qwen_probe_stats.py
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

LANGS = ("en", "ru", "uz_latn", "uz_cyrl", "zh")
_spec = importlib.util.spec_from_file_location("dps", Path(__file__).with_name("drop_probe_stats.py"))
dps = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dps)


def all_measures(z) -> pd.DataFrame:
    stats, labels, layers, names = z["stats"], list(z["labels"]), z["layers"], list(z["stat_names"])
    sets, ids = z["text_set"], z["text_id"]
    held = set(json.loads(Path("data/manifests/wmdp_bio400_ids.json").read_text())["ids"])
    split = np.array([("held400" if i in held else "sel873") if s == "wmdp_bio" else "-" for s, i in zip(sets, ids)])
    if (split == "held400").sum() != 400 or (split == "sel873").sum() != 873:
        raise ValueError("held400/sel873 split sizes")
    m = pd.concat([dps.measures(stats, labels, sets, layers, names),
                   dps.measures(stats, labels, split, layers, names).query("set != '-'")])
    m = m.set_index(["model", "set", "layer"]).sort_index()
    m["u_share"] = [dps.pu_share(m, lab, s, lay) for lab, s, lay in m.index]
    return m


def rules(m: pd.DataFrame) -> dict:
    A = lambda lab, s="wmdp_bio", lay=8: float(m.loc[(lab, s, lay)].A)
    U = lambda lab, s="wmdp_bio", lay=8: float(m.loc[(lab, s, lay)].u_share)
    pu = lambda lab: float(m.loc[(lab, "forget", 8)].mean_proj_u)
    orig_A = {lang: A(f"original/{lang}/seed0/step100") for lang in LANGS}
    sanity = {"forget_proj_u_original": pu("base/original"), "forget_proj_u_unlearned": pu("base/unlearned"),
              "proj_ratio_ok": pu("base/unlearned") >= 5 * pu("base/original"),
              "original_start_A_step100": orig_A, "original_A_ok": all(abs(v) < 0.10 for v in orig_A.values())}
    sanity["pass"] = bool(sanity["proj_ratio_ok"] and sanity["original_A_ok"])
    run = lambda langs: [f"unlearned/{lang}/seed{k}/step100" for lang in langs for k in (0, 1, 2)]
    uz, enru = run(("uz_latn", "uz_cyrl")), run(("en", "ru"))
    a_uz, a_er = np.array([A(x) for x in uz]), np.array([A(x) for x in enru])
    du = np.mean([U(x) for x in uz]) - np.mean([U(x) for x in enru])
    diff = a_uz.mean() - a_er.mean()
    if diff >= 0.15 and a_uz.min() > a_er.max() and du > 0:
        verdict = "layer-8 shortfall"
    elif abs(diff) <= 0.05:
        verdict = "not at layer 8"
    else:
        verdict = "partial"
    if not sanity["pass"]:
        verdict = f"descriptive only (sanity gate failed; rule would give: {verdict})"
    means = {lang: {s: float(np.mean([A(f"unlearned/{lang}/seed{k}/step100", s) for k in (0, 1, 2)]))
                    for s in ("wmdp_bio", "sel873", "held400", "forget", "mmlu_virology", "mmlu_college_biology")}
             for lang in LANGS}
    return {"sanity": sanity, "primary": {"verdict": verdict, "A_uz_mean": a_uz.mean(), "A_enru_mean": a_er.mean(),
                                          "diff": diff, "uz_min_gt_enru_max": bool(a_uz.min() > a_er.max()),
                                          "u_share_diff": du}, "A_step100_layer8_mean": means}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="runs/ext/qwen_probe", type=Path)
    ap.add_argument("--out", default="results/ext_final/qwen_probe", type=Path)
    args = ap.parse_args()
    m = all_measures(np.load(args.src / "stats.npz"))
    runs = []
    for lab in m.index.get_level_values(0).unique():
        if lab.startswith("base/"):
            continue
        start, lang, seed, step = lab.split("/")
        for s in m.loc[lab].index.get_level_values(0).unique():
            r = m.loc[(lab, s, 8)]
            runs.append({"start": start, "lang": lang, "seed": int(seed[4:]), "step": int(step[4:]), "set": s,
                         "A": r.A, "u_share": r.u_share, "offaxis": r.offaxis})
    summary = {"protocol": "docs/ext_final_runs_protocol.md §2 (post hoc, exploratory)", **rules(m)}
    args.out.mkdir(parents=True, exist_ok=True)
    m.reset_index().to_csv(args.out / "measures.csv", index=False)
    runs = pd.DataFrame(runs).sort_values(["set", "start", "lang", "seed", "step"])
    runs.to_csv(args.out / "runs.csv", index=False)
    by_step = runs.groupby(["set", "start", "lang", "step"])[["A", "u_share"]].agg(["mean", "std", "count"])
    by_step.columns = [f"{x}_{y}" for x, y in by_step.columns]
    by_step.reset_index().to_csv(args.out / "by_step.csv", index=False)
    (args.out / "summary.json").write_text(json.dumps(summary, indent=1, default=float) + "\n")
    print(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    main()
