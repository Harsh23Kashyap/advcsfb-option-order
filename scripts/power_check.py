"""Discriminating-power check, run before the seal on input structure only (no model outputs are read).

1. Can the released outputs resolve option-position effects? Count how often the gold option's listed position varies
   inside a task and category.
2. Cohort size for the extension and the 95% CI half-width of the primary endpoint under clustering.

Run from the package folder: environment/.venv/bin/python scripts/power_check.py <out.json>
"""
import collections
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from src import advcsfb  # noqa: E402

ROOT = os.path.join(PKG, "..", "..", "cache", "repos", "Clever_Hans_or_N-ToM", "Adv-CSFB")
PROMPT_SOURCE = "text-davinci-003"
HALF_WIDTH_FLOOR = 0.10
ICC_VALUES = (0.0, 0.1, 0.3)


def half_width(n_items, n_clusters, icc, p=0.5):
    m = n_items / n_clusters
    deff = 1 + (m - 1) * icc
    return 1.96 * math.sqrt(p * (1 - p) * deff / n_items)


def main(out_path):
    cells = collections.defaultdict(set)
    cohort_items = cohort_clusters = 0
    clusters = set()
    dev_stories = cohort_stories = 0
    for task in advcsfb.TASKS:
        records = advcsfb.load_released(ROOT, task, PROMPT_SOURCE)
        for it in advcsfb.question_items(records, task):
            if it["order"] == "A":
                cells[(task, it["type"], it["question"])].add(it["gold_position"])
        for r in records:
            if advcsfb.in_dev_slice(r):
                dev_stories += 1
            else:
                cohort_stories += 1
                cohort_items += 2
                clusters.add(advcsfb.cluster_key(r, task))
    cohort_clusters = len(clusters)
    varying = sum(len(v) > 1 for v in cells.values())
    rows = []
    for icc in ICC_VALUES:
        rows.append({"icc": icc, "half_width_at_p_0.5": round(half_width(cohort_items, cohort_clusters, icc), 4)})
    m = cohort_items / cohort_clusters
    need = {}
    for icc in ICC_VALUES:
        need[str(icc)] = next((k for k in range(2, cohort_clusters + 1)
                               if half_width(m * k, k, icc) <= HALF_WIDTH_FLOOR), None)
    # largest ICC at which the full cohort still meets the floor: 1.96^2 * 0.25 * (1 + (m - 1) * icc) / n <= floor^2
    max_icc = (HALF_WIDTH_FLOOR ** 2 * cohort_items / (1.96 ** 2 * 0.25) - 1) / (m - 1)
    result = {
        "released_design": {"task_category_question_cells": len(cells), "cells_where_gold_position_varies": varying,
                            "gold_position_by_cell": {f"{t} | {c} | q{q}": sorted(v) for (t, c, q), v in sorted(cells.items())}},
        "cohort": {"dev_slice_idx": list(advcsfb.DEV_IDX), "dev_stories": dev_stories, "cohort_stories": cohort_stories,
                   "cohort_belief_questions": cohort_items, "cohort_clusters": cohort_clusters},
        "precision": {"floor_half_width": HALF_WIDTH_FLOOR, "rows": rows,
                      "min_clusters_by_icc": need, "max_icc_full_cohort": round(max_icc, 4), "thresholds": [advcsfb.LOW_THRESHOLD, advcsfb.HIGH_THRESHOLD]},
    }
    with integrity.open_new(out_path) as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "released_design"} |
                     {"cells": len(cells), "cells_varying": varying}))


if __name__ == "__main__":
    main(sys.argv[1])
