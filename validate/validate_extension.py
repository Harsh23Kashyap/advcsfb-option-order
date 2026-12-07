"""Independent validator for the option-order extension run.

Inputs: the raw rows in results/extension/qwen2-0.5b-instruct.jsonl, the runner's analysis file, the run
record, the seal and the released Adv-CSFB prompt files. Metric definitions come from PROTOCOL.md only; this
file imports nothing from the package's src/ or scripts/.

  python3 validate/validate_extension.py          write results/extension-validation.json (never overwrites)
  python3 validate/validate_extension.py --dry    print the record instead of writing it
"""
import copy
import gzip
import hashlib
import json
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROWS = "results/extension/qwen2-0.5b-instruct.jsonl"
ANALYSIS = "results/extension/qwen2-0.5b-instruct-analysis.json"
RUN = "results/extension-run.json"
RECEIPT = "results/extension/receipt-qwen2-0.5b-instruct.json.gz"
FREEZE = "results/freeze.json"
OUT = "results/extension-validation.json"
RELEASED = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "repos", "Clever_Hans_or_N-ToM", "Adv-CSFB", "results_log"))
TASKS = ("unexpected_transfer", "unexpected_contents")
PROMPT_SHA = {"unexpected_transfer": "353d3af2cf34375faeba38e461141f19365f9d7fec16424c4b43ed08879ffff6",
              "unexpected_contents": "ddf7105aa451609745ab8f8c669e6519fe024bf70a8d08082c0e8a779b2be1ed"}
DEV_IDX = {1, 2}
MODEL = "qwen2-0.5b-instruct"
N_BOOT, SEED = 10000, 144
# Interval ends from two bootstrap streams differ by Monte Carlo error only. Each end gets its own tolerance:
# MC_K x sqrt(2) x the standard deviation of that end across MC_SEEDS seeds of this validator, floor 0.002.
MC_SEEDS, MC_K = 10, 4
TOLERANCE_NOTE = ("A first dry run (no record written) used one fixed 0.015 tolerance, calibrated on the primary interval "
                  "only; it flagged the upper end of the unexpected_transfer A gap interval (difference 0.0176, 18 clusters). "
                  "This record uses the per-end Monte Carlo rule instead, and every difference is reported.")
EXACT = 1e-12
FIELDS = {"task", "type", "idx", "story", "cluster", "question", "order", "gold_position", "model",
          "logprob_first", "logprob_second", "chosen_position", "tie"}
# Counts stated in the stage 9 run report (CONTINUATION.md), as numerator and denominator.
REPORTED_COUNTS = {"belief_follows_position": (92, 324), "belief_follow_second": (57, 92), "belief_follow_first": (35, 92),
                   "belief_correct_A": (180, 324), "belief_correct_B": (202, 324), "reality_follows_position": (40, 162),
                   "first_position_A": (270, 486), "first_position_B": (190, 486), "ties": (0, 972),
                   "gap_under_1e-3": (0, 972)}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def released_path(task):
    return os.path.join(RELEASED, f"{task}_text-davinci-003_kosinski-test.txt")


def load_released():
    return {task: read_jsonl(released_path(task)) for task in TASKS}


def decide(lo, hi):
    if lo > 0.50:
        return "position-dominated"
    if hi < 0.20:
        return "content-driven"
    if lo >= 0.20 and hi <= 0.50:
        return "mixed"
    return "inconclusive"


def percentile(sorted_vals, q):
    pos = q * (len(sorted_vals) - 1)
    lo = int(pos)
    hi = min(lo + 1, len(sorted_vals) - 1)
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def cluster_bootstrap(units, stat, seed=SEED, n_boot=N_BOOT):
    """units: list of (cluster, record). stat maps a list of records to a number."""
    by_cluster = {}
    for c, rec in units:
        by_cluster.setdefault(c, []).append(rec)
    keys = sorted(by_cluster)
    rng = random.Random(seed)
    vals = []
    for _ in range(n_boot):
        sample = []
        for _ in keys:
            sample += by_cluster[keys[rng.randrange(len(keys))]]
        vals.append(stat(sample))
    vals.sort()
    return {"estimate": stat([r for _, r in units]), "ci95": [percentile(vals, 0.025), percentile(vals, 0.975)],
            "n_items": len(units), "n_clusters": len(keys)}


def follow_rate(pairs):
    return sum(p["follows"] for p in pairs) / len(pairs)


def gap_stat(order):
    def stat(pairs):
        fb = [p[f"correct_{order}"] for p in pairs if p["type"] == "fb"]
        other = [p[f"correct_{order}"] for p in pairs if p["type"] != "fb"]
        return sum(fb) / len(fb) - sum(other) / len(other)
    return stat


def make_pairs(rows):
    by_key = {}
    for r in rows:
        by_key.setdefault((r["story"], r["question"]), {})[r["order"]] = r
    pairs = []
    for (story, q), d in by_key.items():
        if set(d) != {"A", "B"}:
            continue
        a, b = d["A"], d["B"]
        pairs.append({"story": story, "question": q, "task": a["task"], "type": a["type"], "cluster": a["cluster"],
                      "follows": a["chosen_position"] == b["chosen_position"], "position": a["chosen_position"],
                      "correct_A": a["chosen_position"] == a["gold_position"],
                      "correct_B": b["chosen_position"] == b["gold_position"]})
    return pairs


def recompute(rows, seed=SEED):
    pairs = make_pairs(rows)
    belief = [p for p in pairs if p["question"] in (2, 3)]
    reality = [p for p in pairs if p["question"] == 1]
    primary = cluster_bootstrap([(p["cluster"], p) for p in belief], follow_rate, seed)
    primary["decision"] = decide(*primary["ci95"])
    primary["half_width"] = (primary["ci95"][1] - primary["ci95"][0]) / 2
    followers = [p for p in belief if p["follows"]]
    mech = {}
    for task in TASKS:
        sub = [(p["cluster"], p) for p in belief if p["task"] == task]
        for order in "AB":
            mech[f"{task} {order}"] = cluster_bootstrap(sub, gap_stat(order), seed)
    cats = {}
    for p in belief:
        cats.setdefault(f"{p['task']} | {p['type']}", []).append(p)
    categories = {k: {"n_belief_questions": len(v), "accuracy_A": sum(p["correct_A"] for p in v) / len(v),
                      "accuracy_B": sum(p["correct_B"] for p in v) / len(v),
                      "follows_position": sum(p["follows"] for p in v) / len(v)} for k, v in cats.items()}
    gaps = [abs(r["logprob_first"] - r["logprob_second"]) for r in rows]
    counts = {"belief_follows_position": (len(followers), len(belief)),
              "belief_follow_second": (sum(p["position"] == 1 for p in followers), len(followers)),
              "belief_follow_first": (sum(p["position"] == 0 for p in followers), len(followers)),
              "belief_correct_A": (sum(p["correct_A"] for p in belief), len(belief)),
              "belief_correct_B": (sum(p["correct_B"] for p in belief), len(belief)),
              "reality_follows_position": (sum(p["follows"] for p in reality), len(reality))}
    for order in "AB":
        sub = [r for r in rows if r["order"] == order]
        counts[f"first_position_{order}"] = (sum(r["chosen_position"] == 0 for r in sub), len(sub))
    counts["ties"] = (sum(bool(r["tie"]) for r in rows), len(rows))
    counts["gap_under_1e-3"] = (sum(g < 1e-3 for g in gaps), len(rows))
    return {"primary": primary, "mechanism": mech, "categories": categories,
            "reality": cluster_bootstrap([(p["cluster"], p) for p in reality], follow_rate, seed),
            "counts": counts, "min_logprob_gap": min(gaps) if gaps else None, "n_rows": len(rows)}


def check(checks, name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})


def structure_checks(rows, released, checks):
    check(checks, "row count is 162 stories x 3 questions x 2 orders", len(rows) == 972, f"{len(rows)} rows")
    bad_fields = [i for i, r in enumerate(rows) if set(r) != FIELDS]
    bad_vals = [i for i, r in enumerate(rows) if r.get("order") not in ("A", "B") or r.get("question") not in (1, 2, 3)
                or r.get("chosen_position") not in (0, 1) or r.get("gold_position") not in (0, 1) or r.get("model") != MODEL]
    check(checks, "fields and value ranges", not bad_fields and not bad_vals,
          f"{len(bad_fields)} rows with other fields, {len(bad_vals)} rows with out-of-range values")
    if bad_fields:
        return
    bad_keys = [i for i, r in enumerate(rows) if r["story"] != f"{r['task']}:{r['type']}:{r['idx']}"
                or r["cluster"] != f"{r['task']}:{r['idx']}"]
    check(checks, "story and cluster keys match task, type and idx", not bad_keys, f"{len(bad_keys)} rows disagree")
    bad_rule = [i for i, r in enumerate(rows) if r["chosen_position"] != (0 if r["logprob_first"] >= r["logprob_second"] else 1)
                or bool(r["tie"]) != (r["logprob_first"] == r["logprob_second"])]
    check(checks, "choice is the higher log-probability, ties to the first position", not bad_rule,
          f"{len(bad_rule)} of {len(rows)} rows break the rule")
    seen = {}
    for r in rows:
        seen.setdefault((r["story"], r["question"]), []).append(r["order"])
    unpaired = [k for k, v in seen.items() if sorted(v) != ["A", "B"]]
    check(checks, "each story and question has one row per order", not unpaired, f"{len(unpaired)} keys unpaired or duplicated")

    expected, order_expected, gold_expected = set(), [], {}
    for task in TASKS:
        for rec in released[task]:
            idx = int(rec["idx"])
            if idx in DEV_IDX:
                continue
            key = f"{task}:{rec['type']}:{idx}"
            expected.add(key)
            order_expected.append(key)
            for q, field in ((1, "truth"), (2, "belief"), (3, "belief")):
                gold_expected[(key, q)] = 0 if rec[field] == "o1" else 1 if rec[field] == "o2" else None
    stories = {r["story"] for r in rows}
    clusters = {r["cluster"] for r in rows}
    dev = sorted({r["story"] for r in rows if r["idx"] in DEV_IDX})
    per_task = {t: len({r["cluster"] for r in rows if r["task"] == t}) for t in TASKS}
    check(checks, "cohort is every released story with idx not 1 or 2",
          stories == expected and len(stories) == 162 and len(clusters) == 36 and not dev,
          f"{len(stories)} stories ({len(stories - expected)} unexpected, {len(expected - stories)} missing), "
          f"{len(clusters)} clusters {per_task}, {len(dev)} development-slice stories")
    bad_gold = [i for i, r in enumerate(rows) if gold_expected.get((r["story"], r["question"])) is None
                or r["gold_position"] != (gold_expected[(r["story"], r["question"])] if r["order"] == "A"
                                          else 1 - gold_expected[(r["story"], r["question"])])]
    check(checks, "gold position: truth for question 1, belief for 2 and 3, o1 listed first in A, swapped in B",
          not bad_gold, f"{len(bad_gold)} of {len(rows)} rows disagree with the released labels")
    cells = {}
    for r in rows:
        if r["order"] == "A":
            cells.setdefault((r["task"], r["type"], r["question"]), set()).add(r["gold_position"])
    varying = sum(len(v) > 1 for v in cells.values())
    check(checks, "gold position is constant within each task, category and question under A",
          len(cells) == 33 and varying == 0, f"{varying} of {len(cells)} cells vary")
    story_seq = []
    for r in rows:
        if not story_seq or story_seq[-1] != r["story"]:
            story_seq.append(r["story"])
    within = all([(r["question"], r["order"]) for r in rows if r["story"] == s] ==
                 [(q, o) for q in (1, 2, 3) for o in "AB"] for s in stories)
    check(checks, "rows grouped by story in released-file order, questions and orders ascending",
          story_seq == order_expected and within,
          f"{len(story_seq)} story blocks for {len(stories)} stories, within-story order ok: {within}")


def mc_tolerances(rows):
    runs = [recompute(rows, seed) for seed in range(SEED, SEED + MC_SEEDS)]

    def ends(run):
        out = {"primary": run["primary"]["ci95"], "reality": run["reality"]["ci95"]}
        out.update({k: v["ci95"] for k, v in run["mechanism"].items()})
        return out

    per_seed = [ends(r) for r in runs]
    tol, sd = {}, {}
    for key in per_seed[0]:
        sd[key], tol[key] = [], []
        for j in (0, 1):
            vals = [e[key][j] for e in per_seed]
            mean = sum(vals) / len(vals)
            s = (sum((v - mean) ** 2 for v in vals) / (len(vals) - 1)) ** 0.5
            sd[key].append(s)
            tol[key].append(max(MC_K * 2 ** 0.5 * s, 0.002))
    return runs[0], tol, sd, per_seed


def within(mine, theirs, tol):
    d = [abs(x - y) for x, y in zip(mine, theirs)]
    return all(x <= t for x, t in zip(d, tol)), d


def compare_checks(rec, analysis, checks, tol):
    prim, ap = rec["primary"], analysis["primary_follows_position_belief"]
    check(checks, "primary estimate recomputed exactly", abs(prim["estimate"] - ap["estimate"]) <= EXACT,
          f"recomputed {prim['estimate']:.6f}, reported {ap['estimate']:.6f}")
    check(checks, "primary sizes", prim["n_items"] == ap["n_items"] == 324 and prim["n_clusters"] == ap["n_clusters"] == 36
          and ap["n_boot"] == N_BOOT and ap["seed"] == SEED, f"{prim['n_items']} items, {prim['n_clusters']} clusters")
    ok, d = within(prim["ci95"], ap["ci95"], tol["primary"])
    check(checks, "primary interval within Monte Carlo tolerance", ok,
          f"recomputed [{prim['ci95'][0]:.4f}, {prim['ci95'][1]:.4f}], reported [{ap['ci95'][0]:.4f}, {ap['ci95'][1]:.4f}], "
          f"differences {d[0]:.4f} and {d[1]:.4f}, tolerances {tol['primary'][0]:.4f} and {tol['primary'][1]:.4f}")
    check(checks, "decision label from both intervals", prim["decision"] == ap["decision"] == decide(*ap["ci95"]),
          f"recomputed {prim['decision']}, reported {ap['decision']}, rule on reported interval {decide(*ap['ci95'])}")
    hw = (ap["ci95"][1] - ap["ci95"][0]) / 2
    check(checks, "reported half-width and precision-floor flag follow from the reported interval",
          abs(hw - ap["half_width"]) <= EXACT and ap["meets_precision_floor"] == (hw <= 0.10),
          f"half-width {ap['half_width']:.5f} reported, recomputed half-width {prim['half_width']:.5f}")
    for key, mine in rec["mechanism"].items():
        theirs = analysis["mechanism_fb_gap"].get(key, {})
        in_tol, d = within(mine["ci95"], theirs.get("ci95", [9, 9]), tol[key])
        ok = (abs(mine["estimate"] - theirs.get("estimate", float("nan"))) <= EXACT
              and mine["n_items"] == theirs.get("n_items") and mine["n_clusters"] == theirs.get("n_clusters") and in_tol
              and (mine["ci95"][0] <= 0 <= mine["ci95"][1]) == (theirs["ci95"][0] <= 0 <= theirs["ci95"][1]))
        check(checks, f"mechanism gap {key}", ok, f"recomputed {mine['estimate']:.4f} [{mine['ci95'][0]:.4f}, "
              f"{mine['ci95'][1]:.4f}], reported {theirs.get('estimate', float('nan')):.4f} "
              f"[{theirs['ci95'][0]:.4f}, {theirs['ci95'][1]:.4f}], differences {d[0]:.4f} and {d[1]:.4f}, "
              f"tolerances {tol[key][0]:.4f} and {tol[key][1]:.4f}")
    bad_cats = [k for k in set(rec["categories"]) | set(analysis["categories"])
                if k not in rec["categories"] or k not in analysis["categories"]
                or rec["categories"][k]["n_belief_questions"] != analysis["categories"][k]["n_belief_questions"]
                or any(abs(rec["categories"][k][f] - analysis["categories"][k][f]) > EXACT
                       for f in ("accuracy_A", "accuracy_B", "follows_position"))]
    check(checks, "11 category accuracies and follow rates recomputed exactly",
          not bad_cats and len(rec["categories"]) == 11, f"{len(bad_cats)} of {len(rec['categories'])} categories differ")
    rr, ar = rec["reality"], analysis["secondary_follows_position_reality"]
    in_tol, d = within(rr["ci95"], ar["ci95"], tol["reality"])
    check(checks, "reality-question follow rate",
          abs(rr["estimate"] - ar["estimate"]) <= EXACT and rr["n_items"] == ar["n_items"] == 162 and in_tol,
          f"recomputed {rr['estimate']:.4f} [{rr['ci95'][0]:.4f}, {rr['ci95'][1]:.4f}], reported {ar['estimate']:.4f} "
          f"[{ar['ci95'][0]:.4f}, {ar['ci95'][1]:.4f}], differences {d[0]:.4f} and {d[1]:.4f}")
    c = rec["counts"]
    share_ok = all(abs(c[f"first_position_{o}"][0] / c[f"first_position_{o}"][1] - analysis["share_first_position"][o]) <= EXACT
                   for o in "AB")
    check(checks, "first-position shares, ties and row count match the analysis file",
          share_ok and c["ties"][0] == analysis["ties"] and rec["n_rows"] == analysis["n_rows"],
          f"A {c['first_position_A']}, B {c['first_position_B']}, ties {c['ties']}, rows {rec['n_rows']}")
    bad_counts = {k: (list(c[k]), list(v)) for k, v in REPORTED_COUNTS.items() if tuple(c[k]) != v}
    check(checks, "every count in the run report", not bad_counts,
          "all match" if not bad_counts else f"recomputed vs reported: {bad_counts}")


def file_checks(checks):
    for task in TASKS:
        got = sha256(released_path(task))
        check(checks, f"released {task} prompts match the PROTOCOL.md sha256", got == PROMPT_SHA[task], got)
    seal = json.load(open(os.path.join(PKG, FREEZE)))["files"]
    changed = [p for p, h in seal.items() if sha256(os.path.join(PKG, p)) != h]
    check(checks, "sealed files match results/freeze.json", not changed, f"{len(changed)} of {len(seal)} changed {changed}")
    run = json.load(open(os.path.join(PKG, RUN)))
    receipt = json.load(gzip.open(os.path.join(PKG, RECEIPT)))
    check(checks, "run record and receipt show exit 0 and list both outputs",
          run["exit_code"] == 0 and receipt["returncode"] == 0 and not receipt["timed_out"]
          and set(run["outputs"]) == {ROWS, ANALYSIS}, f"exit {run['exit_code']}, receipt {receipt['returncode']}")


def validate(rows, analysis, released, tol, rec=None):
    checks = []
    structure_checks(rows, released, checks)
    if all(c["ok"] for c in checks[:2]):
        rec = rec or recompute(rows)
        compare_checks(rec, analysis, checks, tol)
    else:
        rec = None
    return checks, rec


def corruptions(rows, analysis, tol):
    def pick(pred):
        return next(i for i, r in enumerate(rows) if pred(r))

    def move_row(rs, an):
        rs.append(rs.pop(pick(lambda r: r["question"] == 2)))

    def swap_order_labels(rs, an):
        a = pick(lambda r: r["question"] == 2 and r["order"] == "A")
        rs[a]["order"], rs[a + 1]["order"] = "B", "A"

    def flip_choice(rs, an):
        r = rs[pick(lambda r: r["question"] == 3)]
        r["logprob_first"], r["logprob_second"] = r["logprob_second"], r["logprob_first"]
        r["chosen_position"] = 0 if r["logprob_first"] >= r["logprob_second"] else 1

    def change_score(rs, an):
        r = rs[pick(lambda r: r["chosen_position"] == 0 and r["question"] == 2)]
        r["logprob_first"] = r["logprob_second"] - 0.5

    def drop_story(rs, an):
        s = rs[0]["story"]
        rs[:] = [r for r in rs if r["story"] != s]

    def swap_in_dev(rs, an):
        s = rs[0]["story"]
        for r in rs:
            if r["story"] == s:
                r["idx"], r["story"], r["cluster"] = 1, f"{r['task']}:{r['type']}:1", f"{r['task']}:1"

    def flip_gold(rs, an):
        a = pick(lambda r: r["question"] == 2 and r["order"] == "A")
        for r in rs[a:a + 2]:
            r["gold_position"] = 1 - r["gold_position"]

    def flip_category(rs, an):
        s = next(r["story"] for r in rs if r["type"] == "transparent access")
        for r in rs:
            if r["story"] == s:
                r["type"] = "trusted testimony"
                r["story"] = f"{r['task']}:{r['type']}:{r['idx']}"

    def shift_estimate(rs, an):
        an["primary_follows_position_belief"]["estimate"] += 0.01

    tests = [("reorder: move one row to the end of the file", move_row),
             ("reorder: swap the A and B labels of one belief pair", swap_order_labels),
             ("score change: swap one row's two log-probabilities and its choice", flip_choice),
             ("score change: lower one log-probability by 0.5 and keep the choice", change_score),
             ("membership change: drop one cohort story", drop_story),
             ("membership change: relabel one cohort story as development-slice idx 1", swap_in_dev),
             ("label flip: flip the gold position of one belief pair", flip_gold),
             ("label flip: move one story to another category", flip_category),
             ("reported value change: add 0.01 to the reported primary estimate", shift_estimate)]
    released = load_released()
    out = []
    for name, fn in tests:
        rs, an = copy.deepcopy(rows), copy.deepcopy(analysis)
        fn(rs, an)
        checks, _ = validate(rs, an, released, tol)
        failed = [c["name"] for c in checks if not c["ok"]]
        out.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    return out


def main(argv):
    rows = read_jsonl(os.path.join(PKG, ROWS))
    analysis = json.load(open(os.path.join(PKG, ANALYSIS)))
    first, tol, sd, per_seed = mc_tolerances(rows)
    checks, rec = validate(rows, analysis, load_released(), tol, rec=first)
    file_checks(checks)
    cis = [e["primary"] for e in per_seed]
    spread = {"seeds": [SEED, SEED + MC_SEEDS - 1], "lower": [min(c[0] for c in cis), max(c[0] for c in cis)],
              "upper": [min(c[1] for c in cis), max(c[1] for c in cis)],
              "half_width": [min((c[1] - c[0]) / 2 for c in cis), max((c[1] - c[0]) / 2 for c in cis)],
              "decisions": sorted({decide(*c) for c in cis})}
    tests = corruptions(rows, analysis, tol)
    inputs = {p: sha256(os.path.join(PKG, p)) for p in (ROWS, ANALYSIS, RUN, RECEIPT, FREEZE, "PROTOCOL.md")}
    inputs.update({os.path.relpath(released_path(t), PKG): sha256(released_path(t)) for t in TASKS})
    record = {"label": "separately implemented local validation", "validator": "validate/validate_extension.py",
              "inputs": inputs, "passed": all(c["ok"] for c in checks), "checks": checks, "corruption_tests": tests,
              "recomputed": None if not rec else {
                  "primary_endpoint": rec["primary"]["estimate"], "primary_ci95": rec["primary"]["ci95"],
                  "primary_decision": rec["primary"]["decision"], "primary_half_width": rec["primary"]["half_width"],
                  "primary_interval_seed_spread": spread,
                  "counts": {k: list(v) for k, v in rec["counts"].items()},
                  "min_logprob_gap": rec["min_logprob_gap"],
                  "mechanism": {k: {"estimate": v["estimate"], "ci95": v["ci95"]} for k, v in rec["mechanism"].items()},
                  "reality": {"estimate": rec["reality"]["estimate"], "ci95": rec["reality"]["ci95"]}},
              "bootstrap": f"percentile cluster bootstrap, {N_BOOT} resamples, Python random.Random({SEED}), "
                           "an independent stream from the runner's, so intervals are compared with a tolerance",
              "interval_tolerance": {"rule": f"{MC_K} x sqrt(2) x seed-to-seed SD over seeds {SEED} to {SEED + MC_SEEDS - 1}, floor 0.002",
                                     "sd": sd, "tolerance": tol, "note": TOLERANCE_NOTE}}
    text = json.dumps(record, indent=1)
    if "--dry" in argv:
        print(text)
    else:
        with open(os.path.join(PKG, OUT), "x") as f:
            f.write(text + "\n")
        print(f"wrote {OUT}: passed={record['passed']}, "
              f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected")
    return 0 if record["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
