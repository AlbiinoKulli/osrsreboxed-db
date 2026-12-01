"""The Sleeping Giants talks live plays that the Wiki transcript leaves out.

Captured from live OSRS: a player who walked off mid-conversation gets a shorter talk, and
inspecting a repaired tool replays Kovac's account of it.
"""

import json

import config

PAGE = "Sleeping Giants"


def variants():
    data = json.loads(
        (config.DOCS_PATH / "npc-dialogues.json").read_text(encoding="utf-8")
    )
    return data[PAGE]["variants"]


def spoken(steps):
    return [step.get("player", step.get("text")) for step in steps]


def test_walked_off_talks_are_added():
    found = variants()
    assert spoken(
        found[
            "what-is-this-a-workshop-for-giants-talking-to-kovac-before-agreeing-to-start"
        ]
    ) == [
        "Okay little one...",
        "ready to make sword now?",
        "Yes! I'm itching to get started.",
        "Kovac get few things ready first...",
        "then we can start.",
    ]
    assert (
        spoken(found["make-a-sword-talking-to-kovac-before-searching-the-crate"])[0]
        == "What was I suppose to be doing again?"
    )
    assert (
        spoken(found["make-a-sword-talking-to-kovac-before-pouring-the-metal"])[0]
        == "What do I need to do again?"
    )


def test_each_repaired_tool_can_be_asked_about_again():
    found = variants()
    for tool, last in [
        ("trip-hammer", "Mhm..."),
        ("grindstone", "Yes."),
        ("polishing-wheel", "That makes sense."),
    ]:
        steps = found[
            f"what-is-this-a-workshop-for-giants-inspecting-the-repaired-{tool}"
        ]
        assert spoken(steps)[0] == "What did this thing do again?"
        assert spoken(steps)[-1] == last
