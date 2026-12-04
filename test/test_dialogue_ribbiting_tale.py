"""The Ribbiting Tale of a Lily Pad Labour Dispute as live words it where the Wiki transcript
differs (RSProx database 1102, 105696 and 106075).

Live puts a comma after "Well" in about two dozen lines, says "This is a dark day", and shows the
frogs' introduction as two chat lines, the second being "Cuthbert.".
"""

import json

import config

PAGE = "The Ribbiting Tale of a Lily Pad Labour Dispute"
FIRST_MEETING = "crazy-frogs-talking-to-the-blue-frogs"


def variants():
    data = json.loads(
        (config.DOCS_PATH / "npc-dialogues.json").read_text(encoding="utf-8")
    )
    return data[PAGE]["variants"]


def spoken():
    texts = []

    def walk(node):
        if isinstance(node, dict):
            for key in ("text", "player"):
                if isinstance(node.get(key), str):
                    texts.append(node[key])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(variants())
    return texts


def test_introduction_is_two_chat_lines():
    steps = variants()[FIRST_MEETING]
    first, second, reply = steps[6:9]
    assert first["speaker"] == "Frog"
    assert first["text"].endswith("and good old Mr Lonesome over there is")
    assert first["text"].startswith("Well, now that we've established")
    assert (second["speaker"], second["text"]) == ("Frog", "Cuthbert.")
    assert reply["player"] == "Pleased to meet you. I'm [player name]."


def test_recorded_commas_after_well():
    texts = spoken()
    for line in (
        "Well, provided that doesn't happen",
        "Well, I had a chat with them, and they're open to engaging in some peace talks.",
        "Well, do they have a leader?",
        "Well, it could be worse. It could be murder!",
        "Oh, well, not really.",
    ):
        assert any(line in text for text in texts), line
    # The Wiki's wording is gone from every variant.
    assert not any("Well provided" in text for text in texts)
    assert "Well do they have a leader?" not in texts


def test_marcellus_sees_a_dark_day():
    texts = spoken()
    assert (
        "I see my worst fears have come to pass. This is a dark day not just for me, "
        "but for all of humanity."
    ) in texts
    assert not any("This is dark day" in text for text in texts)
