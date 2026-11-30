"""What Lies Below keeps the lines the revision 242 capture of a full playthrough sends."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def spoken(node):
    if isinstance(node, list):
        for item in node:
            yield from spoken(item)
    elif isinstance(node, dict):
        if "player" in node:
            yield "Player", node["player"]
        elif node.get("type") == "line":
            yield node.get("speaker"), node.get("text")
        for value in node.values():
            if isinstance(value, (list, dict)):
                yield from spoken(value)


def variants():
    records = json.loads((ROOT / "docs/npc-dialogues.json").read_text(encoding="utf8"))
    return records["What Lies Below"]["variants"]


def test_rat_sends_the_player_to_the_palace_library():
    lines = [
        text
        for _, text in spoken(variants()["handing-the-completed-folder-over-to-rat"])
    ]
    assert any("resides in the Varrock Palace Library." in text for text in lines)
    assert not any("Place Library" in text for text in lines)


def test_rat_asks_to_see_the_letter_before_calling_it_treason():
    choice = next(
        step
        for step in variants()["giving-the-letter-to-rat-burgiss"]
        if step.get("type") == "choice"
    )
    steps = choice["options"][0]["steps"]
    lines = list(spoken(steps))
    assert lines[:2] == [
        ("Player", "Yes! I have a letter for you."),
        ("Rat Burgiss", "A letter for me? Let me see."),
    ]
    assert lines[2][1].startswith("This letter is treasonous!")


def test_surok_delivery_says_the_things_line_once():
    lines = list(
        spoken(
            variants()["talking-to-surok-after-imbuing-the-wand-delivering-the-items"]
        )
    )
    assert lines.count(("Player", "I have the things you wanted!")) == 1
