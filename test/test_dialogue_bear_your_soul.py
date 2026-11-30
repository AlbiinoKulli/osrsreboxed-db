"""Bear Your Soul: the Key Master as captured, and the miniquest's own transcript page."""

import json

import pytest

import config
from scripts.dialogues.update import UNCLOSED_END, apply_capture_lines

LISTEN = "Can you hear many other people around here?"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def dialogues():
    return load(config.DOCS_PATH / "npc-dialogues.json")


def menu(steps):
    return next(step for step in steps if step.get("type") == "choice")["options"]


def option(steps, text):
    return next(entry for entry in menu(steps) if entry["text"] == text)["steps"]


def texts(steps):
    return [entry["text"] for entry in menu(steps)]


def test_key_master_capture_source_is_pinned_to_its_revision_and_lines():
    source = load(config.DATA_PATH / "dialogues" / "capture-sources.json")["Key Master"]
    page = load(config.DATA_PATH / "dialogues" / "wiki-pages.json")[
        "Transcript:Key Master"
    ]
    assert (
        apply_capture_lines("Key Master", page["wikitext"], source, page["revision"])
        != page["wikitext"]
    )
    with pytest.raises(ValueError, match="Stale dialogue capture source"):
        apply_capture_lines(
            "Key Master", "\n" + page["wikitext"], source, page["revision"]
        )


def test_key_master_standard_dialogue_menus(dialogues):
    standard = dialogues["Key Master"]["variants"]["standard-dialogue"]
    assert texts(standard) == ["Why?", LISTEN, "Okay, I'll leave."]
    why = option(standard, "Why?")
    assert why[1] == {"npc": "The voices! The voices in my head!"}
    assert texts(why) == ["Uh-oh! Tell me about those voices.", LISTEN]
    uh_oh = option(why, "Uh-oh! Tell me about those voices.")
    assert uh_oh[1] == {"npc": "They changed me and cursed me to remain here!"}
    assert texts(uh_oh) == [
        "What do you mean they changed you?",
        "What was the curse?",
        LISTEN,
        "Goodbye.",
    ]
    changed = json.dumps(option(uh_oh, "What do you mean they changed you?"))
    assert "Yes, of course they saved me, but look at the cost!" in changed
    assert "They muttered to each other in Archaic Language. After trying" in changed
    curse = json.dumps(option(uh_oh, "What was the curse?"))
    assert "You really do not want to know. Leave this place, human." in curse
    # Only the off-task shout is captured; the on-task branch keeps the Wiki's.
    assert curse.count("THE VOICES! AAAHHHHH! Leave this place, human!") == 1
    assert curse.count("THE VOICES! AAAHHHHH! Leave this place human!") == 1


def test_key_master_listen_answer_is_one_shared_branch(dialogues):
    record = dialogues["Key Master"]
    standard = record["variants"]["standard-dialogue"]
    repair = record["variants"]["during-bear-your-soul"]
    assert texts(repair) == ["What voices?", LISTEN, "Thanks, I will."]
    call = option(repair, LISTEN)
    assert call == option(standard, LISTEN)
    answer = record["branches"][call[0]["branch"]]
    assert answer[0] == {"player": LISTEN}
    assert (answer[1]["speaker"], answer[1]["text"]) == (
        "Keeper of Keys",
        "[adventurers in each cave]",
    )


def test_key_master_after_the_miniquest_resumes_the_voices_menu(dialogues):
    record = dialogues["Key Master"]
    after = record["variants"]["after-bear-your-soul"]
    assert after[:2] == [
        {"player": "Thanks for repairing my soul bearer."},
        {"npc": "The voices! The voices in my head!"},
    ]
    assert after[2]["type"] == "jump"
    resumed = record["branches"][after[2]["steps"][0]["branch"]]
    assert texts(resumed) == ["Uh-oh! Tell me about those voices.", LISTEN]
    assert record["default"] == "standard-dialogue"


def test_bear_your_soul_miniquest_page_is_exported(dialogues):
    record = dialogues["Bear Your Soul"]
    damaged = record["variants"][
        "talking-to-aretha-after-recovering-the-damaged-soul-bearer"
    ]
    about = option(damaged, "About the soul bearer again...")
    assert about[0] == {
        "player": "About the soul bearer again... I've dug it up, but it's damaged."
    }
    assert about[-1] == {"player": "Oh yes, I see."} or about[-1].get("type") == "end"
    # The page's short "{{tact|end}" and trailing navbox leave nothing behind.
    assert '"unavailable"' not in json.dumps(record)
    index = load(config.DOCS_PATH / "npc-dialogue-index.json")
    # The NPC pages stay first; the miniquest page only adds candidates.
    assert [entry["page"] for entry in index["7042"]] == [
        "Transcript:Aretha",
        "Transcript:Bear Your Soul",
    ]
    assert [entry["page"] for entry in index["12599"]] == [
        "Transcript:Key Master",
        "Transcript:Bear Your Soul",
    ]


def test_unclosed_end_is_only_the_short_tag():
    assert UNCLOSED_END.sub(r"\1}", "** {{tact|end}") == "** {{tact|end}}"
    assert UNCLOSED_END.sub(r"\1}", "** {{tact|end}\r\n*") == "** {{tact|end}}\r\n*"
    for line in ("** {{tact|end}}", "** {{tact|end}}  ", "** {{tact|other}}"):
        assert UNCLOSED_END.sub(r"\1}", line) == line


def test_miniquest_page_repair_talk_matches_the_capture(dialogues):
    source = load(config.DATA_PATH / "dialogues" / "capture-sources.json")[
        "Bear Your Soul"
    ]
    page = load(config.DATA_PATH / "dialogues" / "quest-pages.json")[
        "Transcript:Bear Your Soul"
    ]
    with pytest.raises(ValueError, match="Stale dialogue capture source"):
        apply_capture_lines(
            "Bear Your Soul", "\n" + page["wikitext"], source, page["revision"]
        )
    record = dialogues["Bear Your Soul"]
    repair = record["variants"]["talking-to-the-key-master"]
    box = next(step for step in repair if step.get("type") == "message")
    assert box["text"] == "The Key Master repairs your soul bearer."
    assert texts(repair) == ["What voices?", LISTEN, "Thanks, I will."]
    listen = json.dumps(option(repair, LISTEN))
    assert "Keeper of Keys" in listen
    assert "[adventurers in each cave]" in listen
