"""The Queen of Thieves as live sends it (RSProx revision 242, capture 106155)."""

import json
from pathlib import Path

import config
from scripts.dialogues.update import apply_capture_lines

ROOT = Path(__file__).resolve().parents[1]
NAME = "The Queen of Thieves"
TOMAS = "a-bit-of-tomas-and-lawry-talking-to-tomas"
INTRO = (
    "Well there is something I could use some help with. I'm here on behalf of the "
    "Kourend Council to investigate some unusual happenings in Port Piscarilius."
)
MENU = [
    "What are you investigating?",
    "What's the Kourend Council?",
    "Well good luck with that.",
]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def nodes(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from nodes(child)


def record():
    return load(ROOT / "docs/npc-dialogues.json")[NAME]


def follow(quest, steps, visiting=frozenset()):
    for node in steps:
        if node.get("type") == "call" and node["branch"] not in visiting:
            yield from follow(
                quest, quest["branches"][node["branch"]], visiting | {node["branch"]}
            )
        elif node.get("type") == "jump" and node.get("steps"):
            yield from follow(quest, node["steps"], visiting)
        else:
            yield node


def spoken(node):
    return node.get("text") or node.get("npc") or node.get("player")


def test_tomas_offers_a_menu_after_naming_the_council():
    quest = record()
    offer = next(
        steps
        for steps in (
            node.get("steps")
            for node in nodes(quest["variants"][TOMAS])
            if node.get("type") == "condition"
        )
        if steps and spoken(steps[0]) == INTRO
    )
    # Capture tick 3663: the line; tick 3667: the menu the Wiki has as a lone player line.
    menu = offer[1]
    assert menu["type"] == "choice"
    assert [option["text"] for option in menu["options"]] == MENU
    assert len(offer) == 2
    investigating = list(follow(quest, menu["options"][0]["steps"]))
    assert spoken(investigating[0]) == MENU[0]
    assert spoken(investigating[1]).startswith(
        "Port Piscarilius is home to various gangs."
    )
    prompt = next(
        node
        for node in investigating
        if node.get("prompt") == "Start The Queen of Thieves quest?"
    )
    # Capture tick 3734.
    assert [option["text"] for option in prompt["options"]] == ["Yes.", "No."]
    assert prompt["options"][0]["hook"] == "quest:the-queen-of-thieves:start"
    council = list(follow(quest, menu["options"][1]["steps"]))
    assert spoken(council[-2]) == "Can I help you with anything else?"
    assert council[-1]["type"] == "jump"
    leaving = menu["options"][2]["steps"]
    assert spoken(leaving[0]) == MENU[2]


def test_the_captured_wording_reaches_every_copy_of_a_line():
    quest = record()
    lines = [spoken(node) for node in nodes(quest) if isinstance(spoken(node), str)]
    assert not [line for line in lines if "close to the queen" in line]
    assert [line for line in lines if "get close to the Queen and capture her" in line]
    assert not [line for line in lines if "The queen is impressed" in line]
    assert [line for line in lines if "The Queen is impressed." in line]
    assert "So you want me to kill someone?" in lines
    assert "You want me to kill someone?" not in lines
    options = {
        node["text"]
        for node in nodes(quest)
        if isinstance(node.get("steps"), list) and isinstance(node.get("text"), str)
    }
    assert {"Brutally.", "Softly."} <= options
    assert not {"Brutally", "Softly", "Nah."} & options


def test_the_capture_source_still_applies_to_the_cached_revision():
    source = load(config.DATA_PATH / "dialogues" / "capture-sources.json")[NAME]
    page = load(config.DATA_PATH / "dialogues" / "quest-pages.json")[
        f"Transcript:{NAME}"
    ]
    raw = apply_capture_lines(NAME, page["wikitext"], source, page["revision"])
    assert "*** {{topt|What are you investigating?}}" in raw
    assert raw.count("{{topt|What's the Kourend Council?}}") == 2
    assert "{{topt|Nah.}}" not in raw
    assert "The queen is impressed" not in raw
