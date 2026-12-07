"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ROWS = "results/extension/qwen2-0.5b-instruct.jsonl"
ANALYSIS = "results/extension/qwen2-0.5b-instruct-analysis.json"
VALIDATION = "results/extension-validation.json"
CATEGORY_NAMES = {"fb": "false belief", "tb": "true belief", "in->on": "in to on"}


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_rows():
    with open(os.path.join(PKG, ROWS)) as f:
        return [json.loads(line) for line in f if line.strip()]


def project_cases(rows):
    """One entry per story: per question, the released order A and the swapped order B as [gold, lp_first, lp_second, chosen]."""
    stories = {}
    for r in rows:
        s = stories.setdefault(r["story"], {"story": r["story"], "task": r["task"], "category": CATEGORY_NAMES.get(r["type"], r["type"]),
                                            "category_key": r["type"], "idx": r["idx"], "cluster": r["cluster"], "questions": {}})
        q = s["questions"].setdefault(str(r["question"]), {})
        q[r["order"]] = [r["gold_position"], r["logprob_first"], r["logprob_second"], r["chosen_position"]]
    return list(stories.values())


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    validation = json.load(open(os.path.join(PKG, VALIDATION)))
    assert ROWS in validation["inputs"] and ANALYSIS in validation["inputs"], "projected files are not validation inputs"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun["matched"] is True, "rerun did not match"
    analysis = json.load(open(os.path.join(PKG, ANALYSIS)))
    counts = validation["recomputed"]["counts"]
    primary = analysis["primary_follows_position_belief"]
    reality = analysis["secondary_follows_position_reality"]
    assert counts["belief_follows_position"][1] == primary["n_items"] and counts["reality_follows_position"][1] == reality["n_items"]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "model": "Qwen2-0.5B-Instruct",
        "sources": {"rows": ROWS, "rows_sha256": sha256(os.path.join(PKG, ROWS)), "analysis": ANALYSIS},
        "primary": {"count": counts["belief_follows_position"][0], "n": primary["n_items"], "estimate": primary["estimate"],
                    "ci95": primary["ci95"], "decision": primary["decision"], "n_clusters": primary["n_clusters"]},
        "reality": {"count": counts["reality_follows_position"][0], "n": reality["n_items"], "estimate": reality["estimate"], "ci95": reality["ci95"]},
        "cases": project_cases(load_rows()),
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote", os.path.relpath(OUT, PKG), len(data["cases"]), "stories")


if __name__ == "__main__":
    main()
