"""Secrets of the North keeps each Hazeel Cult side to itself and shows the disguised heads."""

import json
from pathlib import Path

import config
from scripts.dialogues import update
from scripts.dialogues.hooks import speaker_ids

ROOT = Path(__file__).resolve().parents[1]
NAME = "Secrets of the North"


def record():
    path = ROOT / "docs/npc-dialogues.json"
    return json.loads(path.read_text(encoding="utf8"))[NAME]


def walk(nodes):
    for node in nodes:
        yield node
        yield from walk(node.get("steps", []))
        for option in node.get("options", []):
            yield from walk(option.get("steps", []))


def test_annotation_changes_only_the_three_reviewed_bullet_depths():
    page = json.loads(
        (config.DATA_PATH / "dialogues" / "quest-pages.json").read_text(encoding="utf8")
    )[f"Transcript:{NAME}"]
    structure = json.loads(
        (config.DATA_PATH / "dialogues" / "runtime-bindings.json").read_text(
            encoding="utf8"
        )
    )[NAME]["structure"]
    assert structure["revision"] == page["revision"]
    annotated = update.apply_structure_annotations(
        NAME, page["wikitext"], structure, page["revision"]
    )
    changed = [
        number
        for number, pair in enumerate(
            zip(page["wikitext"].splitlines(), annotated.splitlines()), 1
        )
        if pair[0] != pair[1]
    ]
    assert changed == [473, 499, 523]


def test_each_side_summons_hazeel_inside_its_own_condition():
    steps = record()["variants"]["on-the-trail-talking-to-hazeel-alomone"]
    opposed, helped = steps[0], steps[1]
    assert opposed["text"] == "If the player opposed the cult:"
    assert helped["text"] == "If the player helped the cult:"
    # Nothing of either side is left outside its condition.
    assert not [step for step in steps[2:] if step.get("type") == "action"]
    actions = [
        [node["text"] for node in walk(side["steps"]) if node.get("type") == "action"]
        for side in (opposed, helped)
    ]
    assert actions == [
        ["Khazard appears before Hazeel, Clivet, and the player."],
        ["Hazeel appears.", "Khazard appears before Hazeel, Alomone, and the player."],
    ]


def test_disguised_speakers_get_the_disguise_chathead():
    lines = {
        node["speaker"]: node.get("speaker_ids")
        for variant in record()["variants"].values()
        for node in walk(variant)
        if node.get("type") == "line" and "(" in node.get("speaker", "")
    }
    assert lines == {
        "Big Fish (Hazeel)": [12053],
        "Dead Wolf (General Khazard)": [12060],
    }


def test_a_disguise_needs_both_names_to_be_participants():
    participants = ["Dead Wolf", "General Khazard"]
    identities = {
        "Dead Wolf": ([2], {"Dead Wolf"}),
        "General Khazard": ([1], {"General Khazard"}),
    }
    assert speaker_ids("Dead Wolf (General Khazard)", participants, identities) == [2]
    assert speaker_ids("Dead Wolf (Hazeel)", participants, identities) == []
    assert speaker_ids("Big Fish (General Khazard)", participants, identities) == []
