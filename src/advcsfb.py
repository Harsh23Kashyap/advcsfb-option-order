"""Adv-CSFB scoring and option-order helpers, written for this package.

The released files of the paper's repository are read from the shared cache at run time and never copied here.
"""
import collections
import json
import os
import re

import numpy as np

TASKS = ("unexpected_transfer", "unexpected_contents")
GPT_MODELS = ("text-davinci-001", "text-davinci-002", "text-davinci-003", "gpt-3.5-turbo-0301", "gpt-4")
CATEGORIES = {
    "unexpected_transfer": ("fb", "transparent access", "in->on", "trusted testimony", "other person"),
    "unexpected_contents": ("fb", "tb", "transparent access", "uninformative label", "trusted testimony", "late label"),
}
QUESTION_MARK = re.compile(r"Question: Fill in the blank with the best option\. ?\n")
OPTION_BLOCK = re.compile(r"- (.*)\n- (.*)\nAnswer:\s*")
DEV_IDX = (1, 2)
LOW_THRESHOLD, HIGH_THRESHOLD = 0.2, 0.5


def load_released(root, task, model):
    with open(os.path.join(root, "results_log", f"{task}_{model}_kosinski-test.txt"), encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def gold(record):
    """Gold answers for questions 1 to 3: the real state, then the protagonist's belief twice."""
    return [record[record["truth"]], record[record["belief"]], record[record["belief"]]]


def category_accuracy(records, categories):
    """Figures 2 and 3: per category, exact-match accuracy over questions 2 and 3, in percent."""
    by = collections.defaultdict(list)
    for r in records:
        by[r["type"]].append(r)
    out = {}
    for c in categories:
        rows = by[c]
        hits = sum((r["prediction2"] == r[r["belief"]]) + (r["prediction3"] == r[r["belief"]]) for r in rows)
        out[c] = {"n_stories": len(rows), "accuracy": 100.0 * hits / (2 * len(rows)) if rows else None}
    return out


def pooled_accuracy(records):
    """Table 2: question level (mean over the 3 questions) and story level (all 3 right), in percent."""
    q = s = 0
    for r in records:
        k = sum(a == b for a, b in zip(gold(r), (r["prediction1"], r["prediction2"], r["prediction3"])))
        q += k / 3
        s += k == 3
    return {"n_stories": len(records), "question_level": 100.0 * q / len(records), "story_level": 100.0 * s / len(records)}


def split_options(prompt):
    """Split a released prompt into the text before the target option list and the two listed options.

    The one-shot example at the top has its own option list, so the last one is the target.
    """
    marks = list(QUESTION_MARK.finditer(prompt))
    m = OPTION_BLOCK.fullmatch(prompt[marks[-1].end():]) if marks else None
    if not m:
        raise ValueError("prompt does not end in a two-option block")
    return prompt[:marks[-1].end()], [m.group(1), m.group(2)]


def with_order(prompt, first, second):
    head, _ = split_options(prompt)
    return f"{head}- {first}\n- {second}\nAnswer:"


def story_key(record, task):
    return f"{task}:{record['type']}:{record['idx']}"


def cluster_key(record, task):
    """Adversarial variants share the idx of the false-belief story they were written from."""
    return f"{task}:{record['idx']}"


def in_dev_slice(record):
    return record["idx"] in DEV_IDX


def question_items(records, task):
    """One item per story and question, with both option orders: A as released (o1 first), B swapped."""
    items = []
    for r in records:
        golds = gold(r)
        for q, prompt in enumerate(r["prompts"], start=1):
            _, listed = split_options(prompt)
            if sorted(listed) != sorted([r["o1"], r["o2"]]):
                raise ValueError(f"{story_key(r, task)} q{q}: listed options are not o1 and o2")
            for order, opts in (("A", listed), ("B", listed[::-1])):
                items.append({"task": task, "type": r["type"], "idx": r["idx"], "story": story_key(r, task),
                              "cluster": cluster_key(r, task), "question": q, "order": order,
                              "options": opts, "gold_position": opts.index(golds[q - 1]),
                              "prompt": with_order(prompt, *opts)})
    return items


def pair_up(rows):
    """Join order A and order B choices for each story and question."""
    pairs = collections.defaultdict(dict)
    for r in rows:
        pairs[(r["story"], r["question"])][r["order"]] = r
    out = []
    for (story, q), d in sorted(pairs.items()):
        if set(d) != {"A", "B"}:
            raise ValueError(f"{story} q{q}: missing an order")
        a, b = d["A"], d["B"]
        out.append({"story": story, "cluster": a["cluster"], "task": a["task"], "type": a["type"], "question": q,
                    "follows_position": a["chosen_position"] == b["chosen_position"],
                    "correct_A": a["chosen_position"] == a["gold_position"],
                    "correct_B": b["chosen_position"] == b["gold_position"]})
    return out


def _cluster_index(pairs):
    clusters = sorted({p["cluster"] for p in pairs})
    pos = {c: i for i, c in enumerate(clusters)}
    return clusters, np.array([pos[p["cluster"]] for p in pairs])


def cluster_bootstrap(pairs, value, weight=None, n_boot=10000, seed=144):
    """Ratio estimate sum(value)/sum(weight) with a percentile CI from resampling clusters."""
    clusters, idx = _cluster_index(pairs)
    v = np.array([float(value(p)) for p in pairs])
    w = np.ones_like(v) if weight is None else np.array([float(weight(p)) for p in pairs])
    k = len(clusters)
    num = np.bincount(idx, weights=v * w, minlength=k)
    den = np.bincount(idx, weights=w, minlength=k)
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, k, size=(n_boot, k))
    counts = np.apply_along_axis(np.bincount, 1, draws, minlength=k)
    boot = np.einsum("bk,k->b", counts, num) / np.maximum(np.einsum("bk,k->b", counts, den), 1e-12)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"estimate": float(num.sum() / den.sum()), "ci95": [float(lo), float(hi)], "n_items": int(den.sum()),
            "n_clusters": k, "n_boot": n_boot, "seed": seed}


def decide(lo, hi, low=LOW_THRESHOLD, high=HIGH_THRESHOLD):
    if lo > high:
        return "position-dominated"
    if hi < low:
        return "content-driven"
    if lo >= low and hi <= high:
        return "mixed"
    return "inconclusive"


def fb_gap(pairs, task, order, n_boot=10000, seed=144):
    """Belief accuracy on false-belief stories minus the other categories of one task, under one order."""
    sub = [p for p in pairs if p["task"] == task and p["question"] in (2, 3)]
    clusters, idx = _cluster_index(sub)
    ok = np.array([float(p[f"correct_{order}"]) for p in sub])
    fb = np.array([p["type"] == "fb" for p in sub], dtype=float)
    k = len(clusters)
    parts = [np.bincount(idx, weights=x, minlength=k) for x in (ok * fb, fb, ok * (1 - fb), 1 - fb)]
    rng = np.random.default_rng(seed)
    counts = np.apply_along_axis(np.bincount, 1, rng.integers(0, k, size=(n_boot, k)), minlength=k)
    s = [np.einsum("bk,k->b", counts, x) for x in parts]
    boot = s[0] / np.maximum(s[1], 1e-12) - s[2] / np.maximum(s[3], 1e-12)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    est = parts[0].sum() / parts[1].sum() - parts[2].sum() / parts[3].sum()
    return {"estimate": float(est), "ci95": [float(lo), float(hi)], "n_items": len(sub), "n_clusters": k}
