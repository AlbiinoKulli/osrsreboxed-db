"""Tribal Totem and Wizard Cromperty's greeting as live sends them (RSProx revisions 241 and 242)."""

import json
from pathlib import Path

import config
from scripts.dialogues.update import apply_capture_lines

ROOT = Path(__file__).resolve().parents[1]
GREETING = "Hello there. My name is Cromperty. I am a wizard, and an inventor."
MINE_OPTION = "Can you teleport me to the Rune Essence Mine?"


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


def record(name):
    return load(ROOT / "docs/npc-dialogues.json")[name]


def test_the_quest_sends_the_captured_prompt_greeting_and_option():
    quest = record("Tribal Totem")
    prompts = {node["prompt"] for node in nodes(quest) if "prompt" in node}
    assert "Start the Tribal Totem quest?" in prompts
    assert "Start The Tribal Totem quest?" not in prompts
    cromperty = quest["variants"][
        "investigating-the-gpdt-depot-talking-to-wizard-cromperty"
    ]
    assert cromperty[0]["text"] == GREETING
    options = [
        node["text"] for node in nodes(cromperty) if "steps" in node and "text" in node
    ]
    assert MINE_OPTION in options
    # The essence teleport keeps the id its consumers key on.
    assert any(node.get("id") == "EkCGKW" for node in nodes(cromperty))


def test_cromperty_greets_with_the_captured_line():
    first = record("Wizard Cromperty")["variants"]["standard-dialogue"][0]
    assert (first.get("npc") or first.get("text")) == GREETING


def test_the_capture_sources_still_apply_to_the_cached_revisions():
    sources = load(config.DATA_PATH / "dialogues" / "capture-sources.json")
    for name, pages in (
        ("Tribal Totem", "quest-pages.json"),
        ("Wizard Cromperty", "wiki-pages.json"),
    ):
        page = load(config.DATA_PATH / "dialogues" / pages)[f"Transcript:{name}"]
        raw = apply_capture_lines(
            name, page["wikitext"], sources[name], page["revision"]
        )
        assert GREETING in raw
        assert "I am a Wizard" not in raw
