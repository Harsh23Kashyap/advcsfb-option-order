"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
CATEGORY_NAMES = {"fb": "false belief", "tb": "true belief", "in->on": "in to on"}


def main():
    data = json.load(open(DIST))
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")

    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    rows_path = os.path.join(PKG, data["sources"]["rows"])
    if hashlib.sha256(open(rows_path, "rb").read()).hexdigest() != data["sources"]["rows_sha256"]:
        problems.append("results rows changed since the projection")
    rows = [json.loads(line) for line in open(rows_path) if line.strip()]
    seen = 0
    cases = {c["story"]: c for c in data["cases"]}
    for r in rows:
        case = cases.get(r["story"])
        if case is None:
            problems.append(f"story {r['story']} missing")
            continue
        meta = (case["task"], case["category_key"], case["idx"], case["cluster"], case["category"])
        if meta != (r["task"], r["type"], r["idx"], r["cluster"], CATEGORY_NAMES.get(r["type"], r["type"])):
            problems.append(f"story {r['story']} metadata differs")
        got = case["questions"].get(str(r["question"]), {}).get(r["order"])
        if got != [r["gold_position"], r["logprob_first"], r["logprob_second"], r["chosen_position"]]:
            problems.append(f"{r['story']} question {r['question']} order {r['order']} differs")
        seen += 1
    if seen != sum(len(q) for c in data["cases"] for q in c["questions"].values()) or seen != len(rows):
        problems.append("projected row count differs from results")

    analysis = json.load(open(os.path.join(PKG, data["sources"]["analysis"])))
    counts = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["recomputed"]["counts"]
    p, s = analysis["primary_follows_position_belief"], analysis["secondary_follows_position_reality"]
    if data["primary"] != {"count": counts["belief_follows_position"][0], "n": p["n_items"], "estimate": p["estimate"], "ci95": p["ci95"],
                           "decision": p["decision"], "n_clusters": p["n_clusters"]}:
        problems.append("primary differs from the analysis file")
    if data["reality"] != {"count": counts["reality_follows_position"][0], "n": s["n_items"], "estimate": s["estimate"], "ci95": s["ci95"]}:
        problems.append("reality differs from the analysis file")
    # The chart prints these values at three decimals; each printed string must be a claim display value.
    shown = {v for c in data["claims"] for v in c["display_values"]}
    for value in (p["estimate"], *p["ci95"], s["estimate"], *s["ci95"]):
        if f"{value:.3f}" not in shown:
            problems.append(f"chart label {value:.3f} is not a claim display value")
    for p_ in problems:
        print("FAIL", p_)
    print("projection check", "FAIL" if problems else "PASS", f"({seen} rows compared)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
