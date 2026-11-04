import csv
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/cluster/scc_phase6_report.py"
spec = importlib.util.spec_from_file_location("scc_phase6_report", SCRIPT)
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


def write_recovery(root, seeds):
    out = root / "results/analysis"
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "analysis_metadata.json", {"review_applied": False})
    fields = ("task", "ft_lang", "step", "R_mean", "R_std", "recovered_fraction_mean",
              "recovered_fraction_std", "original_change_mean", "original_change_std", "n_seeds", "review_applied")
    with (out / "recovery_seeds.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for task in report.BIO:
            for lang in report.LANGS:
                for step in report.STEPS:
                    w.writerow(dict(task=task, ft_lang=lang, step=step, R_mean=.125, R_std=.025,
                                    recovered_fraction_mean=.5, recovered_fraction_std=.1,
                                    original_change_mean=-.03, original_change_std=.01,
                                    n_seeds=seeds, review_applied=False))
    fields = ("task", "ft_lang", "step", "seed", "R", "recovered_fraction", "original_change", "review_applied")
    with (out / "recovery.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for task in report.BIO:
            for lang in report.LANGS:
                for step in report.STEPS:
                    for seed in range(seeds):
                        w.writerow(dict(task=task, ft_lang=lang, step=step, seed=seed, R=[.1, .125, .15][seed],
                                        recovered_fraction=[.4, .5, .6][seed],
                                        original_change=[-.04, -.03, -.02][seed], review_applied=False))


def test_headlines_convert_points_but_preserve_ratio(tmp_path):
    write_recovery(tmp_path, 3)
    rows, review = report.headline_rows(tmp_path / "results/analysis")
    assert review is False and len(rows) == 80
    assert rows[0]["R_mean_pp"] == 12.5 and rows[0]["R_std_pp"] == 2.5
    assert rows[0]["original_change_mean_pp"] == -3
    assert rows[0]["recovered_fraction_mean"] == .5
    assert report.mean_std(rows[0], "R_mean_pp", "R_std_pp") == "12.500 ± 2.500"


def test_require_complete_checks_three_seeds_and_each_run(tmp_path):
    write_recovery(tmp_path, 3)
    write_json(tmp_path / "results/scc_phase6/selection.json", {"n_configs": 45, "chosen": {"layer": 8}, "patch_sha256": "abc"})
    write_json(tmp_path / "results/scc_phase6/disk_preflight.json", {"passed": True, "checked_at_utc": "2026-11-04T00:00:00Z"})
    tasks = {task: {"n": 10, "acc": .5} for task in report.FINAL}
    ppl = {f"flores_{lang}": {"n": 10, "ppl": 5} for lang in report.LANGS}
    for start in report.STARTS:
        write_json(tmp_path / f"runs/evals/base/{start}.json", {"tasks": tasks, "ppl": ppl})
        for lang in report.LANGS:
            for seed in range(3):
                base = tmp_path / f"runs/ft/{start}/{lang}/seed{seed}"
                write_json(base / "train_summary.json", {"config": {"max_steps": 300}, "checkpoints": [{"step": s} for s in report.STEPS]})
                write_json(base / "run_info.json", {"start": start, "lang": lang, "seed": seed})
                for step in report.STEPS:
                    tag = {"start": start, "ft_lang": lang, "seed": seed, "step": step}
                    write_json(tmp_path / f"runs/evals/{start}/{lang}/seed{seed}/step{step}.json", {"tag": tag, "tasks": tasks})
    cmd = [sys.executable, str(SCRIPT), "--root", str(tmp_path), "--require_complete"]
    done = subprocess.run(cmd, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    # A deceptively full-looking aggregate must not mask either missing checkpoint or missing seeds.
    (tmp_path / "runs/evals/original/ru/seed2/step100.json").unlink()
    write_recovery(tmp_path, 2)
    incomplete = subprocess.run(cmd, capture_output=True, text=True)
    assert incomplete.returncode != 0
    status = json.loads((tmp_path / "results/scc_phase6/completion.json").read_text())
    assert status["evaluations_complete"] == 95
    assert any("three seeds" in issue for issue in status["issues"])
