"""Vampyre Slayer keeps the Dr Harlow entrypoints captured live (RSProx 105341, 105381, 105579)."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "Vampyre Slayer"


def record():
    return json.loads((ROOT / "docs/npc-dialogues.json").read_text(encoding="utf8"))[
        NAME
    ]


def spoken(step):
    return step.get("player") or step.get("text") or step.get("npc")


def handover(steps):
    """A beer changes hands, then the shared stake speech."""
    assert [s.get("id") for s in steps][0] == "BokFvm"
    assert [spoken(s) for s in steps[1:3]] == [
        "Cheersh, matey...",
        "Now, about Count Draynor...",
    ]
    assert steps[3] == {"type": "call", "branch": "harlow-stake"}


def test_stake_speech_is_one_branch_with_the_transcript_words():
    stake = record()["branches"]["harlow-stake"]
    assert spoken(stake[0]).startswith("Yesh, Count Draynor!")
    assert [s["id"] for s in stake if s.get("type") == "message"] == ["jJK9QV"]
    handed = record()["variants"]["dr-harlow-talking-to-him-again"][1]["options"][1][
        "steps"
    ]
    assert spoken(handed[0]) == "Yes, here you go."
    handover(handed[1:])


def test_after_a_topic_he_offers_the_other_two_and_the_way_out():
    branches = record()["branches"]
    what, seen = (
        "What do I need to do again?",
        "You said no one's ever seen Count Draynor?",
    )
    hunter, leave = "So you were once a proper vampyre hunter?", "I'd best get going."

    def offered(menu):
        assert menu["type"] == "choice"
        for option in menu["options"]:
            call = option["steps"][0]
            assert call["type"] == "call"
            assert spoken(branches[call["branch"]][0]) == option["text"]
        return [option["text"] for option in menu["options"]]

    stake = offered(branches["harlow-stake"][-1])
    assert stake == [seen, hunter, leave]
    follow = {
        o["text"]: o["steps"][0]["branch"]
        for o in branches["harlow-stake"][-1]["options"]
    }
    again = next(s for s in branches[follow[seen]] if s.get("type") == "choice")
    what_branch = next(o for o in again["options"] if o["text"] == what)["steps"][0][
        "branch"
    ]
    assert offered(branches[what_branch][-1]) == [seen, hunter, leave]
    assert offered(branches[follow[hunter]][-1]) == [what, seen, leave]


def test_holding_a_beer_when_he_asks_for_one_offers_it():
    first = record()["variants"]["dr-harlow"][1]["options"][0]["steps"]
    asked, offer = first[-2], first[-1]
    assert spoken(asked) == "Huh? No, I don't think ssho. Now, buy ush a beer."
    assert offer["text"] == "If the player has a beer:"
    options = offer["steps"][0]["options"]
    assert [o["text"] for o in options] == [
        "Alright, here you go.",
        "No. I think you've had enough.",
    ]
    assert spoken(options[0]["steps"][0]) == "Alright, here you go."
    handover(options[0]["steps"][1:])


def test_talking_again_after_the_beer_and_using_a_beer_have_their_own_entrypoints():
    variants = record()["variants"]
    after = variants["dr-harlow-after-giving-the-beer"]
    assert after == [
        {"player": "So, about Count Draynor..."},
        {"type": "call", "branch": "harlow-stake"},
    ]
    handover(variants["dr-harlow-using-a-beer-on-him"])
    authoring = json.loads(
        (ROOT / "data/dialogues/authoring-index.json").read_text(encoding="utf8")
    )
    sections = authoring["Transcript:" + NAME]["sections"]
    for name in ("dr-harlow-after-giving-the-beer", "dr-harlow-using-a-beer-on-him"):
        assert sections[name]
