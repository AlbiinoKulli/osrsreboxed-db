"""Dunstan's sled menu as the live game sends it.

The Wiki's "Troll Romance" transcript indents "I need a sled!!" a level short, which put
it in the opening menu and left the follow-up menu with only the spikes question.
"""

import json

import config

PAGE = "Troll Romance"
VARIANT = "finding-the-flowers-talking-to-dunstan"


def load(name):
    return json.loads((config.DOCS_PATH / name).read_text(encoding="utf-8"))


def test_sled_request_is_in_the_menu_after_talk_about_a_quest():
    opening = load("npc-dialogues.json")[PAGE]["variants"][VARIANT][0]["options"]
    assert [option["text"] for option in opening] == [
        "Talk about a quest.",
        "Talk about something else.",
    ]

    follow_up = opening[0]["steps"][-1]["options"]
    assert [option["text"] for option in follow_up] == [
        "Can you put some spikes on my Climbing boots?",
        "I need a sled!!",
        "Is it OK if I use your anvil?",
        "Nothing, thanks.",
    ]
    sled = follow_up[1]["steps"]
    assert sled[0] == {"player": "I need a sled!!"}
    assert [option["text"] for option in sled[1]["steps"][0]["options"]] == [
        "Yes.",
        "No.",
    ]
