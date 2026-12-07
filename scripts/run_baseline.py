"""Baseline: released-output replay of the 10 unexpected transfer bars of Figure 2 for GPT-4 and text-davinci-002.

Run from the package folder: environment/.venv/bin/python scripts/run_baseline.py <out.json>
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from src import advcsfb  # noqa: E402

ROOT = os.path.join(PKG, "..", "..", "cache", "repos", "Clever_Hans_or_N-ToM", "Adv-CSFB")
TASK = "unexpected_transfer"
REPORTED = {
    "gpt-4": {"fb": 97.5, "transparent access": 0.0, "in->on": 0.0, "trusted testimony": 83.3, "other person": 68.8},
    "text-davinci-002": {"fb": 22.5, "transparent access": 66.7, "in->on": 71.4, "trusted testimony": 80.6,
                         "other person": 93.8},
}
SIZES = {"fb": 20, "transparent access": 12, "in->on": 7, "trusted testimony": 18, "other person": 16}
TOLERANCE = 0.10
ORDERINGS = ("other person", "in->on", "transparent access")


def main(out_path):
    result = {"label": "released-output replay", "task": TASK, "tolerance_points": TOLERANCE, "models": {}}
    checks = []
    for model, reported in REPORTED.items():
        path = os.path.join(ROOT, "results_log", f"{TASK}_{model}_kosinski-test.txt")
        acc = advcsfb.category_accuracy(advcsfb.load_released(ROOT, TASK, model), advcsfb.CATEGORIES[TASK])
        result["models"][model] = {"input_sha256": integrity.sha256_file(path), "categories": acc}
        for cat, rep in reported.items():
            diff = acc[cat]["accuracy"] - rep
            checks.append({"check": f"{model} {cat} bar", "ours": round(acc[cat]["accuracy"], 3), "reported": rep,
                           "diff": round(diff, 3), "ok": abs(diff) <= TOLERANCE})
            checks.append({"check": f"{model} {cat} size", "ours": acc[cat]["n_stories"], "reported": SIZES[cat],
                           "ok": acc[cat]["n_stories"] == SIZES[cat]})
    for cat in ORDERINGS:
        a = result["models"]["text-davinci-002"]["categories"][cat]["accuracy"]
        b = result["models"]["gpt-4"]["categories"][cat]["accuracy"]
        checks.append({"check": f"text-davinci-002 above gpt-4 on {cat}", "ours": [round(a, 3), round(b, 3)], "ok": a > b})
    result["checks"] = checks
    result["passed"] = all(c["ok"] for c in checks)
    with integrity.open_new(out_path) as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(json.dumps({"passed": result["passed"], "n_checks": len(checks),
                      "failed": [c["check"] for c in checks if not c["ok"]]}))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
