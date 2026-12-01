"""Shadows of Custodia: the captured wording, the hand-in's endings and two lost jumps.

The cached Wiki page ends Captain Ariadna's longbow hand-in with "{{tact|below}}" and the
bartender's repeat with "{{tact|above}}", neither of which resolved, and files the
reinforced-wall longbow answer under "not reinforced". The corrections are capture-sources
input over the cached revision (rsprox 106074, 4190 and 3127).
"""

import json

import config

PAGE = "Shadows of Custodia"
HAND_IN = "helping-around-town-talking-to-captain-ariadna"
PARENTS = "helping-around-town-talking-to-aemilia-or-francis"
RIGHT = "Right... Not quite the solution I was after, but it's a start. "
WALL_DONE = RIGHT + "I guess I'd better go check in"
WALL_PENDING = RIGHT + "I have a wall I need to look at"


def record():
    path = config.DOCS_PATH / "npc-dialogues.json"
    return json.loads(path.read_text(encoding="utf-8"))[PAGE]


def walk(steps, branches):
    for step in steps or []:
        yield step
        if step.get("type") == "call":
            yield from walk(branches[step["branch"]], branches)
        yield from walk(step.get("steps"), branches)
        for option in step.get("options", []):
            yield from walk(option.get("steps"), branches)


def spoken(page, variant):
    steps = walk(page["variants"][variant], page.get("branches", {}))
    return [step.get("player") or step.get("text") or "" for step in steps]


def test_both_hand_ins_reach_both_endings():
    page = record()
    for variant in (HAND_IN, HAND_IN + "-talking-to-her-again"):
        lines = spoken(page, variant)
        assert any(line.startswith("Well, not a lot really.") for line in lines)
        assert any(line.startswith(WALL_DONE) for line in lines)
        assert any(line.startswith(WALL_PENDING) for line in lines)
        steps = walk(page["variants"][variant], page.get("branches", {}))
        assert not [step for step in steps if step.get("type") == "jump"]


def test_bartender_repeat_offers_the_second_menu():
    page = record()
    variant = page["variants"]["parents-anguish-talking-to-the-bartender"]
    steps = list(walk(variant, page.get("branches", {})))
    assert not [step for step in steps if step.get("type") == "jump"]
    menus = [
        [option["text"] for option in step["options"]]
        for step in steps
        if step.get("type") == "choice"
    ]
    assert menus.count(["Let's see what you have.", "No thanks."]) == 2
    assert {"player": "No thanks."} in steps


def test_the_reinforced_wall_longbow_answer_sits_under_reinforced():
    variant = record()["variants"][PARENTS]
    groups = {step["text"]: step["steps"] for step in variant if "steps" in step}
    reinforced = groups["If the player has reinforced the wall:"]
    pending = groups["If the player has not reinforced the wall:"]
    assert [step["text"] for step in reinforced] == [
        "The player has not talked to Captain Ariadna:",
        "If the player has agreed to get some longbows:",
    ]
    assert len(pending) == 1


def test_captured_wording():
    text = json.dumps(record())
    for expected in (
        "scratching at a post?",
        "scraping against things! They're",
        "I'm here to help.",
        "the disappearance of your sons?",
        "but the next, they'd gone.",
        "a strange sticky red substance",
        "you should go and see Ariadna",
        "stop it happening again!",
        "bringing those boys back into town.",
        "any sign of the other missing people?",
        "As you wish.",
    ):
        assert expected in text
    assert "disappearnce" not in text
