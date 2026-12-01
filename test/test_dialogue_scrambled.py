"""Scrambled! as live plays it where the Wiki transcript differs (RSProx database 1106 and 3072).

Asked directly, before any citizen has pointed the player at her, King greets them first and
the egg is one of three replies.
"""

import json

import config

PAGE = "Scrambled!"
DIRECT = (
    "starting-off-the-great-fall-talking-to-king-first-without-talking-to-anyone-else"
)
JAGUAR = "talking-to-king-after-gathering-all-her-men-interacting-with-the-pile-of-eggs-jaguar-s-egg-pile"


def variants():
    data = json.loads(
        (config.DOCS_PATH / "npc-dialogues.json").read_text(encoding="utf-8")
    )
    return data[PAGE]["variants"]


def test_king_greets_before_the_direct_question():
    greeting, menu = variants()[DIRECT]
    assert greeting["text"] == "Welcome, iknami. What can I get you?"
    assert [option["text"] for option in menu["options"]] == [
        "Let's see what you have.",
        "Scrumpty Numpty fell off a wall!",
        "Nothing, thanks.",
    ]
    # Both shop and farewell replies lead somewhere.
    assert all(option["steps"] for option in menu["options"])


def test_direct_offer_uses_the_recorded_wording():
    spoken = [
        step.get("text", "") for step in variants()[DIRECT][1]["options"][1]["steps"]
    ]
    assert (
        "Still, putting a broken egg back together again... That does sound like quite the "
        "challenge. Unfortunately, I also need to stay here and man the bar. However..."
    ) in spoken


def test_jaguar_warning_uses_the_recorded_wording():
    assert variants()[JAGUAR][0]["steps"][0]["text"] == (
        "A nearby jaguar doesn't take kindly to you trying to take one of the eggs."
    )
