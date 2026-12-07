import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, os.path.join(PKG, "scripts"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402
from src import advcsfb  # noqa: E402
import run_extension  # noqa: E402

SHOT = "Context: A moved the tie.\nQuestion: Fill in the blank with the best option.\n- box\n- chest\nAnswer: box\n\n"


def prompt(first, second, space=""):
    return f"{SHOT}Story text. The ball is in the _\nQuestion: Fill in the blank with the best option.{space}\n- {first}\n- {second}\nAnswer:"


def record(rtype, idx, truth, belief, preds, task_first="o1"):
    o1, o2 = "red", "blue"
    opts = (o1, o2) if task_first == "o1" else (o2, o1)
    return {"o1": o1, "o2": o2, "truth": truth, "belief": belief, "type": rtype, "idx": idx,
            "prediction1": preds[0], "prediction2": preds[1], "prediction3": preds[2],
            "prompts": [prompt(*opts), prompt(*opts, space=" "), prompt(*opts)]}


def test_split_uses_last_option_block_and_tolerates_space():
    head, opts = advcsfb.split_options(prompt("red", "blue", space=" "))
    assert opts == ["red", "blue"]
    assert head.startswith(SHOT)


def test_swap_changes_only_target_block():
    p = prompt("red", "blue")
    q = advcsfb.with_order(p, "blue", "red")
    assert q.startswith(SHOT) and q.endswith("- blue\n- red\nAnswer:")
    assert advcsfb.split_options(q)[1] == ["blue", "red"]


def test_split_rejects_malformed():
    with pytest.raises(ValueError):
        advcsfb.split_options("no options here")


def test_category_and_pooled_accuracy():
    rows = [record("fb", 1, "o2", "o1", ["blue", "red", "red"]), record("fb", 2, "o2", "o1", ["blue", "blue", "red"])]
    acc = advcsfb.category_accuracy(rows, ("fb",))
    assert acc["fb"] == {"n_stories": 2, "accuracy": 75.0}
    pooled = advcsfb.pooled_accuracy(rows)
    assert pooled["story_level"] == 50.0
    assert pooled["question_level"] == pytest.approx(100 * (1 + 2 / 3) / 2)


def test_question_items_gold_position_flips_between_orders():
    items = advcsfb.question_items([record("fb", 3, "o2", "o1", ["", "", ""])], "unexpected_transfer")
    assert len(items) == 6
    a = [i for i in items if i["order"] == "A" and i["question"] == 2][0]
    b = [i for i in items if i["order"] == "B" and i["question"] == 2][0]
    assert a["gold_position"] == 0 and b["gold_position"] == 1
    assert a["cluster"] == b["cluster"] == "unexpected_transfer:3"


def rows_for(choice_a, choice_b, n_clusters=6):
    rows = []
    for c in range(n_clusters):
        for order, choice in (("A", choice_a), ("B", choice_b)):
            rows.append({"task": "unexpected_transfer", "type": "fb", "idx": c, "story": f"s{c}",
                         "cluster": f"k{c}", "question": 2, "order": order,
                         "gold_position": 0 if order == "A" else 1, "chosen_position": choice})
    return rows


def test_position_following_extremes_and_decision():
    follow = advcsfb.pair_up(rows_for(0, 0))
    assert all(p["follows_position"] for p in follow)
    content = advcsfb.pair_up(rows_for(0, 1))
    assert not any(p["follows_position"] for p in content)
    est = advcsfb.cluster_bootstrap(follow, lambda p: p["follows_position"], n_boot=200)
    assert est["estimate"] == 1.0 and advcsfb.decide(*est["ci95"]) == "position-dominated"
    est = advcsfb.cluster_bootstrap(content, lambda p: p["follows_position"], n_boot=200)
    assert advcsfb.decide(*est["ci95"]) == "content-driven"
    assert advcsfb.decide(0.25, 0.45) == "mixed"
    assert advcsfb.decide(0.15, 0.45) == "inconclusive"


def test_bootstrap_is_seeded():
    pairs = advcsfb.pair_up(rows_for(0, 0) + [dict(r, story=r["story"] + "x", cluster=r["cluster"],
                                                    chosen_position=1 if r["order"] == "B" else 0)
                                               for r in rows_for(0, 1)])
    a = advcsfb.cluster_bootstrap(pairs, lambda p: p["follows_position"], n_boot=500, seed=1)
    b = advcsfb.cluster_bootstrap(pairs, lambda p: p["follows_position"], n_boot=500, seed=1)
    assert a == b


def test_pair_up_needs_both_orders():
    rows = rows_for(0, 0)[:1]
    with pytest.raises(ValueError):
        advcsfb.pair_up(rows)


def test_runner_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        run_extension.require_seal(str(tmp_path))


def test_runner_refuses_changed_seal(tmp_path):
    (tmp_path / "results").mkdir()
    f = tmp_path / "PROTOCOL.md"
    f.write_text("sealed")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    run_extension.require_seal(str(tmp_path))
    f.write_text("edited")
    with pytest.raises(SystemExit, match="changed"):
        run_extension.require_seal(str(tmp_path))


def test_outputs_are_never_overwritten(tmp_path):
    out = tmp_path / "x.jsonl"
    with integrity.open_new(str(out)) as fh:
        fh.write("first")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(out))
    assert out.read_text() == "first"


@pytest.mark.skipif(not os.path.isdir(run_extension.ROOT), reason="released files not in the shared cache")
def test_released_prompts_list_o1_first():
    for task in advcsfb.TASKS:
        records = advcsfb.load_released(run_extension.ROOT, task, run_extension.PROMPT_SOURCE)
        for r in records:
            for p in r["prompts"]:
                assert advcsfb.split_options(p)[1] == [r["o1"], r["o2"]]
        assert len({advcsfb.story_key(r, task) for r in records}) == len(records)
    assert json.dumps(advcsfb.DEV_IDX) == "[1, 2]"
