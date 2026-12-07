"""Check a case exported from the site's case inspector against the site data and the validated results file.

Usage: python3 tools/check_export.py <export.json>   (run from the package folder)
Exit 0 and print PASS when every check holds; otherwise print each failure and exit 1.
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
QUESTION_ROLES = {1: "Reality question", 2: "First belief question", 3: "Second belief question"}


def site_data():
    for rel in ("website/dist/data.json", "website/public/data.json"):
        path = os.path.join(PKG, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no website/dist/data.json or website/public/data.json")


def main(path):
    exp = json.load(open(path))
    data = site_data()
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "kind", "model", "source_rows", "rows_sha256", "case"):
        if key not in exp:
            problems.append(f"missing field {key}")
    if problems:
        return problems
    if exp["schema"] != 1 or exp["kind"] != "swap ladder case":
        problems.append("unexpected schema or kind")
    if exp["package_version"] != data["package_version"]:
        problems.append("package version differs from the site data")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("site data does not match its own data_sha256")
    if exp["data_sha256"] != data["data_sha256"]:
        problems.append("export data_sha256 differs from the site data")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if not exp["claim_ids"] or not set(exp["claim_ids"]) <= claim_ids:
        problems.append(f"claim ids not all in claims.json: {exp['claim_ids']}")
    if exp["model"] != data["model"] or exp["source_rows"] != data["sources"]["rows"] or exp["rows_sha256"] != data["sources"]["rows_sha256"]:
        problems.append("model or source file differs from the site data")

    rows_path = os.path.join(PKG, exp["source_rows"])
    if hashlib.sha256(open(rows_path, "rb").read()).hexdigest() != exp["rows_sha256"]:
        problems.append("results file hash differs from the export")
    rows = [json.loads(line) for line in open(rows_path) if line.strip()]
    case = exp["case"]
    site_case = next((c for c in data["cases"] if c["story"] == case["story"]), None)
    if site_case is None:
        return problems + [f"story {case['story']} not in the site data"]
    for key in ("task", "category", "cluster"):
        if case.get(key) != site_case[key]:
            problems.append(f"case {key} differs from the site data")
    questions = {q["question"]: q for q in case.get("questions", [])}
    if sorted(questions) != [1, 2, 3]:
        problems.append("the export must hold questions 1, 2 and 3")
    for number, q in questions.items():
        if q.get("role") != QUESTION_ROLES.get(number):
            problems.append(f"question {number}: role label differs")
        for order in ("A", "B"):
            got = q[order]
            src = next((r for r in rows if r["story"] == case["story"] and r["question"] == number and r["order"] == order), None)
            if src is None:
                problems.append(f"question {number} order {order}: no row in the results file")
                continue
            want = {k: src[k] for k in ("gold_position", "logprob_first", "logprob_second", "chosen_position")}
            if got != want:
                problems.append(f"question {number} order {order}: values differ from the results file")
            if site_case["questions"][str(number)][order] != [want["gold_position"], want["logprob_first"], want["logprob_second"], want["chosen_position"]]:
                problems.append(f"question {number} order {order}: values differ from the site data")
            recomputed = 0 if got["logprob_first"] > got["logprob_second"] else 1
            if recomputed != got["chosen_position"]:
                problems.append(f"question {number} order {order}: chosen position does not follow the higher log-probability")
        if q.get("kept_listed_position") != (q["A"]["chosen_position"] == q["B"]["chosen_position"]):
            problems.append(f"question {number}: kept_listed_position label is wrong")
    return problems


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    found = main(sys.argv[1])
    for p in found:
        print("FAIL", p)
    print("export check", "FAIL" if found else "PASS")
    sys.exit(1 if found else 0)
