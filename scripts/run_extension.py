"""Option-order extension runner.

Each cohort question is scored twice with a local model, once with the options in the released order (o1 first)
and once swapped. The model picks the option with the higher summed log-probability after "Answer:".

From the package folder:
  environment/.venv/bin/python scripts/run_extension.py preflight <model_tag> [cached]   development slice only
  environment/.venv/bin/python scripts/run_extension.py run <model_tag>                 sealed run of one model, then analysis
"""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from src import advcsfb  # noqa: E402

CACHE = os.path.join(PKG, "..", "..", "cache")
ROOT = os.path.join(CACHE, "repos", "Clever_Hans_or_N-ToM", "Adv-CSFB")
PROMPT_SOURCE = "text-davinci-003"
MODELS = {
    "qwen2-0.5b-instruct": ("Qwen/Qwen2-0.5B-Instruct@c540970f9e29518b1d8f06ab8b24cba66ad77b6d",
                            "130282af0dfa9fe5840737cc49a0d339d06075f83c5a315c3372c9a0740d0b96"),
    "qwen2-1.5b-instruct": ("Qwen/Qwen2-1.5B-Instruct@2ebb13f1f55edeb5bd4b108d0ad589397a6ee4ac",
                            "302e327795994403cb1e3cb6a3345c76b246b894d14078c936b570c83a4e9057"),
}
PRIMARY = "qwen2-0.5b-instruct"
OUT_DIR = os.path.join(PKG, "results", "extension")


def require_seal(pkg=PKG):
    seal_path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal_path):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(pkg)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + ", ".join(changed))


def cohort_items(dev):
    items = []
    for task in advcsfb.TASKS:
        records = [r for r in advcsfb.load_released(ROOT, task, PROMPT_SOURCE) if advcsfb.in_dev_slice(r) == dev]
        items += advcsfb.question_items(records, task)
    return items


def load_model(tag):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    rel, digest = MODELS[tag]
    path = os.path.join(CACHE, "models", rel)
    if integrity.sha256_file(os.path.join(path, "model.safetensors")) != digest:
        raise SystemExit(f"{tag}: model.safetensors does not match the pinned sha256")
    torch.manual_seed(0)
    torch.set_num_threads(4)
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, trust_remote_code=False)
    model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True, trust_remote_code=False,
                                                 use_safetensors=True, torch_dtype=torch.float32)
    model.eval()
    return tok, model


def option_logprobs(tok, model, prompt, options):
    import torch

    prefix = tok(prompt, add_special_tokens=False)["input_ids"]
    scores = []
    for opt in options:
        cont = tok(" " + opt, add_special_tokens=False)["input_ids"]
        ids = torch.tensor([prefix + cont])
        with torch.no_grad():
            logits = model(ids).logits[0, len(prefix) - 1:-1].float()
        logp = torch.log_softmax(logits, dim=-1)
        scores.append(float(logp[torch.arange(len(cont)), torch.tensor(cont)].sum()))
    return scores


def story_logprobs(tok, model, story_items):
    """Score every option of one story's items; the story text is run once and its key-value cache reused.

    Token ids are the same as option_logprobs uses, so the scores match it up to float rounding.
    """
    import copy

    import torch

    seqs = []
    for it in story_items:
        prefix = tok(it["prompt"], add_special_tokens=False)["input_ids"]
        for opt in it["options"]:
            seqs.append((len(prefix), prefix + tok(" " + opt, add_special_tokens=False)["input_ids"]))
    shortest = min(n for n, _ in seqs)
    common = 0
    while common < shortest - 1 and all(f[common] == seqs[0][1][common] for _, f in seqs):
        common += 1
    scores = []
    with torch.no_grad():
        cache = model(torch.tensor([seqs[0][1][:common]]), use_cache=True).past_key_values
        for n, full in seqs:
            out = model(torch.tensor([full[common:]]), past_key_values=copy.deepcopy(cache), use_cache=True)
            logp = torch.log_softmax(out.logits[0, n - 1 - common:len(full) - 1 - common].float(), dim=-1)
            cont = full[n:]
            scores.append(float(logp[torch.arange(len(cont)), torch.tensor(cont)].sum()))
    return [scores[i:i + 2] for i in range(0, len(scores), 2)]


def score(tag, items, out_path, progress_path, cached=True):
    tok, model = load_model(tag)
    started = time.time()
    stories = {}
    for it in items:
        stories.setdefault(it["story"], []).append(it)
    done = 0
    with integrity.open_new(out_path) as out:
        for story_items in stories.values():
            if cached:
                lps = story_logprobs(tok, model, story_items)
            else:
                lps = [option_logprobs(tok, model, it["prompt"], it["options"]) for it in story_items]
            for it, lp in zip(story_items, lps):
                row = {k: it[k] for k in ("task", "type", "idx", "story", "cluster", "question", "order", "gold_position")}
                row.update({"model": tag, "logprob_first": lp[0], "logprob_second": lp[1],
                            "chosen_position": 0 if lp[0] >= lp[1] else 1, "tie": lp[0] == lp[1]})
                out.write(json.dumps(row) + "\n")
            done += len(story_items)
            integrity.append_progress(progress_path, {"model": tag, "done": done, "total": len(items),
                                                      "seconds": round(time.time() - started, 1)})


def analyze(rows):
    pairs = advcsfb.pair_up(rows)
    belief = [p for p in pairs if p["question"] in (2, 3)]
    primary = advcsfb.cluster_bootstrap(belief, lambda p: p["follows_position"])
    primary["decision"] = advcsfb.decide(*primary["ci95"])
    primary["half_width"] = (primary["ci95"][1] - primary["ci95"][0]) / 2
    primary["meets_precision_floor"] = primary["half_width"] <= 0.10
    mech = {f"{task} {order}": advcsfb.fb_gap(pairs, task, order) for task in advcsfb.TASKS for order in "AB"}
    cats = {}
    for task in advcsfb.TASKS:
        for cat in advcsfb.CATEGORIES[task]:
            sub = [p for p in belief if p["task"] == task and p["type"] == cat]
            cats[f"{task} | {cat}"] = {"n_belief_questions": len(sub),
                                      **{f"accuracy_{o}": sum(p[f"correct_{o}"] for p in sub) / len(sub) for o in "AB"},
                                      "follows_position": sum(p["follows_position"] for p in sub) / len(sub)}
    reality = [p for p in pairs if p["question"] == 1]
    first_share = {o: sum(r["chosen_position"] == 0 for r in rows if r["order"] == o) / sum(r["order"] == o for r in rows)
                   for o in "AB"}
    return {"primary_follows_position_belief": primary, "mechanism_fb_gap": mech, "categories": cats,
            "secondary_follows_position_reality": advcsfb.cluster_bootstrap(reality, lambda p: p["follows_position"]),
            "share_first_position": first_share, "ties": sum(r["tie"] for r in rows), "n_rows": len(rows)}


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def main(argv):
    cmd = argv[0]
    if cmd == "preflight":
        tag = argv[1]
        d = os.path.join(PKG, "results", "preflight")
        os.makedirs(d, exist_ok=True)
        name = tag + ("-cached" if len(argv) > 2 and argv[2] == "cached" else "")
        items = cohort_items(dev=True)
        score(tag, items, os.path.join(d, f"{name}.jsonl"), os.path.join(d, f"{name}.progress.jsonl"),
              cached=name.endswith("-cached"))
        with integrity.open_new(os.path.join(d, f"{name}-analysis.json")) as f:
            json.dump(analyze(read_jsonl(os.path.join(d, f"{name}.jsonl"))), f, indent=1)
        return 0
    require_seal()
    if cmd == "worker":
        tag = argv[1]
        score(tag, cohort_items(dev=False), os.path.join(OUT_DIR, f"{tag}.jsonl"),
              os.path.join(OUT_DIR, f"{tag}.progress.jsonl"))
        return 0
    if cmd != "run":
        raise SystemExit(f"unknown command {cmd}")
    tag = argv[1]
    os.makedirs(OUT_DIR, exist_ok=True)
    env = {"PATH": "/usr/bin:/bin", "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false"}
    receipt = f"results/extension/receipt-{tag}.json.gz"
    rec = integrity.run_with_receipt([sys.executable, os.path.abspath(__file__), "worker", tag],
                                     os.path.join(PKG, receipt), cwd=PKG, timeout=5400, env=env)
    outputs = []
    if rec["returncode"] == 0:
        with integrity.open_new(os.path.join(OUT_DIR, f"{tag}-analysis.json")) as f:
            json.dump(analyze(read_jsonl(os.path.join(OUT_DIR, f"{tag}.jsonl"))), f, indent=1)
        outputs = [f"results/extension/{tag}.jsonl", f"results/extension/{tag}-analysis.json"]
    if tag == PRIMARY:
        with integrity.open_new(os.path.join(PKG, "results", "extension-run.json")) as f:
            json.dump({"ran": True, "model": tag, "exit_code": rec["returncode"], "seconds": rec["seconds"],
                       "receipt": receipt, "outputs": outputs, "failure_kept": rec["returncode"] != 0}, f, indent=1)
    return rec["returncode"] or 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
