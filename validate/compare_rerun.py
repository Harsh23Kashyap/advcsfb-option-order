"""Compare the clean rerun (results/rerun/, results/rerun-baseline/) with the first runs.

Extension, by the PROTOCOL.md rerun tolerance: the same chosen position on every item, except items whose two
log-probabilities differ by less than 1e-3, and at most 2 such flips; log-probabilities within 1e-3; the primary
estimate within 0.01; the same decision label. Baseline replay: the whole record must be identical, because it is
arithmetic on fixed released files. Timings are excluded. Imports nothing from the package's src/ or scripts/.

  python3 validate/compare_rerun.py           write results/rerun.json (never overwrites)
  python3 validate/compare_rerun.py --dry A B compare two row files and print, write nothing
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "results/extension/qwen2-0.5b-instruct.jsonl"
RERUN = "results/rerun/qwen2-0.5b-instruct.jsonl"
FIRST_ANALYSIS = "results/extension/qwen2-0.5b-instruct-analysis.json"
RERUN_ANALYSIS = "results/rerun/qwen2-0.5b-instruct-analysis.json"
FIRST_BASELINE = "results/baseline/baseline-replay.json"
RERUN_BASELINE = "results/rerun-baseline/baseline-replay.json"
LP_TOL, FLIP_MARGIN, MAX_FLIPS, PRIMARY_TOL = 1e-3, 1e-3, 2, 0.01
KEY = ("story", "question", "order")
P = "."
COMMANDS = [
    ("cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i "
     f"PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX={P}/.rerun-outer-pycache "
     f"{P}/environment/.venv/bin/python -B {P}/scripts/rerun_extension.py rerun qwen2-0.5b-instruct"),
    (f"cd {P} && integrity.run_with_receipt([environment/.venv/bin/python, -B, scripts/run_baseline.py, "
     "results/rerun-baseline/baseline-replay.json], env PATH=/usr/bin:/bin PYTHONDONTWRITEBYTECODE=1 "
     f"PYTHONPYCACHEPREFIX={P}/.rerun-baseline-pycache)"),
    f"cd {P} && python3 -B validate/compare_rerun.py",
]


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def compare(first, rerun, first_an=None, rerun_an=None):
    diffs = []
    a = {tuple(r[k] for k in KEY): r for r in first}
    b = {tuple(r[k] for k in KEY): r for r in rerun}
    if set(a) != set(b) or len(a) != len(first) or len(b) != len(rerun):
        diffs.append(f"item sets differ: {len(set(a) - set(b))} only in first run, {len(set(b) - set(a))} only in rerun")
    flips, bad_flips, lp_max = 0, 0, 0.0
    for k in set(a) & set(b):
        x, y = a[k], b[k]
        for f in ("task", "type", "idx", "cluster", "gold_position", "model"):
            if x[f] != y[f]:
                diffs.append(f"{k}: {f} differs")
        lp_max = max(lp_max, abs(x["logprob_first"] - y["logprob_first"]), abs(x["logprob_second"] - y["logprob_second"]))
        if x["chosen_position"] != y["chosen_position"]:
            flips += 1
            if abs(x["logprob_first"] - x["logprob_second"]) >= FLIP_MARGIN:
                bad_flips += 1
    if bad_flips:
        diffs.append(f"{bad_flips} chosen-position changes on items with a gap of at least {FLIP_MARGIN}")
    if flips - bad_flips > MAX_FLIPS:
        diffs.append(f"{flips - bad_flips} near-tie flips, more than {MAX_FLIPS}")
    if lp_max > LP_TOL:
        diffs.append(f"largest log-probability difference {lp_max:.3g} over {LP_TOL}")
    summary = {"items": len(set(a) & set(b)), "flips": flips, "max_logprob_diff": lp_max}
    if first_an is not None and rerun_an is not None:
        p, q = first_an["primary_follows_position_belief"], rerun_an["primary_follows_position_belief"]
        summary.update({"primary_first": p["estimate"], "primary_rerun": q["estimate"],
                        "decision_first": p["decision"], "decision_rerun": q["decision"]})
        if abs(p["estimate"] - q["estimate"]) > PRIMARY_TOL:
            diffs.append(f"primary estimate {q['estimate']:.4f} vs {p['estimate']:.4f}, over {PRIMARY_TOL}")
        if p["decision"] != q["decision"]:
            diffs.append(f"decision label {q['decision']} vs {p['decision']}")
    return diffs, summary


def main(argv):
    if argv and argv[0] == "--dry":
        diffs, summary = compare(read_jsonl(argv[1]), read_jsonl(argv[2]))
        print(json.dumps({"differences": diffs, "summary": summary}, indent=1))
        return 0
    first, rerun = read_jsonl(os.path.join(PKG, FIRST)), read_jsonl(os.path.join(PKG, RERUN))
    first_an = json.load(open(os.path.join(PKG, FIRST_ANALYSIS)))
    rerun_an = json.load(open(os.path.join(PKG, RERUN_ANALYSIS)))
    diffs, summary = compare(first, rerun, first_an, rerun_an)
    summary["analysis_identical"] = first_an == rerun_an
    base_a = json.load(open(os.path.join(PKG, FIRST_BASELINE)))
    base_b = json.load(open(os.path.join(PKG, RERUN_BASELINE)))
    summary["baseline_identical"] = base_a == base_b
    summary["baseline_passed"] = [base_a.get("passed"), base_b.get("passed")]
    if base_a != base_b:
        diffs.append("baseline replay record differs from the first baseline record")
    record = {"label": "clean rerun",
              "environment": "same locked environment/.venv from environment/uv.lock (no new build); outer and worker "
                             "processes started with an emptied environment, python -B, PYTHONDONTWRITEBYTECODE=1 "
                             "and an empty PYTHONPYCACHEPREFIX; worker HF_HOME and XDG_CACHE_HOME in an empty scratch "
                             "directory; model loaded from its pinned local files, sha256 checked",
              "commands": COMMANDS,
              "compared": ["rows[story, question, order].chosen_position", "rows[].logprob_first", "rows[].logprob_second",
                           "rows[].task/type/idx/cluster/gold_position/model",
                           "primary_follows_position_belief.estimate", "primary_follows_position_belief.decision",
                           "results/rerun-baseline/baseline-replay.json (whole record)"],
              "excluded_fields": ["timings", "progress seconds", "receipt seconds", "rerun-run.json seconds"],
              "tolerances": {"logprob": LP_TOL, "flip_margin": FLIP_MARGIN, "max_near_tie_flips": MAX_FLIPS,
                             "primary_estimate": PRIMARY_TOL, "decision": "exact", "baseline_replay": "exact"},
              "matched": not diffs, "differences": diffs, "summary": summary}
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
    print(f"wrote results/rerun.json: matched={record['matched']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
