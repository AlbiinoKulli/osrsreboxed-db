"""Vampyre Slayer keeps the Dr Harlow entrypoints captured live (RSProx 105341, 105381, 105579)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Vampyre Slayer"


def record():
    return json.loads((ROOT / "docs/npc-dialogues.json").read_text(encoding="utf8"))[NAME]


def spoken(step):
    return step.get("player") or step.get("text") or step.get("npc")


def handover(steps):
    """A beer changes hands, then the shared stake speech."""
    assert [s.get("id") for s in steps][0] == "BokFvm"
    assert [spoken(s) for s in steps[1:3]] == ["Cheersh, matey...", "Now, about Count Draynor..."]
    assert steps[3] == {"type": "call", "branch": "harlow-stake"}


def test_stake_speech_is_one_branch_with_the_transcript_words():
    stake = record()["branches"]["harlow-stake"]
    assert spoken(stake[0]).startswith("Yesh, Count Draynor!")
    assert [s["id"] for s in stake if s.get("type") == "message"] == ["jJK9QV"]
    handed = record()["variants"]["dr-harlow-talking-to-him-again"][1]["options"][1]["steps"]
    assert spoken(handed[0]) == "Yes, here you go."
    handover(handed[1:])


def test_holding_a_beer_when_he_asks_for_one_offers_it():
    first = record()["variants"]["dr-harlow"][1]["options"][0]["steps"]
    asked, offer = first[-2], first[-1]
    assert spoken(asked) == "Huh? No, I don't think ssho. Now, buy ush a beer."
    assert offer["text"] == "If the player has a beer:"
    options = offer["steps"][0]["options"]
    assert [o["text"] for o in options] == ["Alright, here you go.", "No. I think you've had enough."]
    assert spoken(options[0]["steps"][0]) == "Alright, here you go."
    handover(options[0]["steps"][1:])


def test_talking_again_after_the_beer_and_using_a_beer_have_their_own_entrypoints():
    variants = record()["variants"]
    after = variants["dr-harlow-after-giving-the-beer"]
    assert after == [{"player": "So, about Count Draynor..."}, {"type": "call", "branch": "harlow-stake"}]
    handover(variants["dr-harlow-using-a-beer-on-him"])
    authoring = json.loads((ROOT / "data/dialogues/authoring-index.json").read_text(encoding="utf8"))
    sections = authoring["Transcript:" + NAME]["sections"]
    for name in ("dr-harlow-after-giving-the-beer", "dr-harlow-using-a-beer-on-him"):
        assert sections[name]
