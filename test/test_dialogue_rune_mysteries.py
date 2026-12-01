"""Rune Mysteries dialogue the server plays, against Transcript:Rune Mysteries.

The nested "Okay, here you are." after Sedridor proves who he is says the reply
and then {{tact|above}}. The nearest earlier "Okay, here you are." line is inside
that option's "does not have the talisman" branch, and resolving to the tail after
it played that branch to a player holding the talisman.
"""

import json

import config
from scripts.dialogues import update
from scripts.dialogues.hooks import enrich_records

VARIANT = "delivering-the-talisman-talking-to-archmage-sedridor"


def follow(record, steps, visiting=frozenset()):
    result = []
    for node in steps:
        if node.get("type") == "call" and node["branch"] not in visiting:
            result.extend(
                follow(
                    record,
                    record["branches"][node["branch"]],
                    visiting | {node["branch"]},
                )
            )
        elif node.get("type") == "jump" and node.get("steps"):
            result.extend(follow(record, node["steps"], visiting))
        else:
            result.append(node)
    return result


def option(options, text):
    return next(entry for entry in options if entry["text"] == text)


def assert_both_branches(record, steps):
    conditions = [
        node["text"]
        for node in follow(record, steps)
        if node.get("type") == "condition"
    ]
    assert conditions[:2] == [
        "If the player has the talisman:",
        "If the player does not have the talisman:",
    ]


def test_a_jump_inside_the_option_keeps_to_the_repeated_branch():
    raw = (
        "==Talking==\n"
        "* '''Alice:''' Capes?\n"
        "* {{tselect}}\n"
        "* {{topt|May I buy a cape?}}\n"
        "** {{tcond|If the player has no cape:}}\n"
        "*** '''Player:''' May I buy a cape?\n"
        "*** '''Alice:''' Most certainly.\n"
        "*** {{tact|end}}\n"
        "** {{tcond|If the player has a cape:}}\n"
        "*** '''Player:''' May I buy a cape?\n"
        "*** {{tact|above}}"
    )
    value = update.gameplay_npc("A quest", update.parse_npc("A quest", raw))
    value["source"] = {"page": "Transcript:A quest", "revision": 1}
    enrich_records({}, {"A quest": value}, {}, update.clean, {})
    menu = next(
        node for node in value["variants"]["talking"] if node.get("type") == "choice"
    )
    has_cape = option(menu["options"], "May I buy a cape?")["steps"][1]["steps"]
    spoken = [node.get("text") for node in follow(value, has_cape)]

    assert "Most certainly." in spoken
    assert not any(node.get("type") == "condition" for node in follow(value, has_cape))


def test_a_reply_repeated_inside_a_condition_names_the_whole_option():
    raw = (
        "==Talking==\n"
        "* '''Alice:''' Hand it over.\n"
        "* {{tselect}}\n"
        "* {{topt|Okay, here you are.}}\n"
        "** '''Player:''' Okay, here you are.\n"
        "** {{tcond|If the player has the talisman:}}\n"
        "*** '''Alice:''' Thank you.\n"
        "*** {{tact|end}}\n"
        "** {{tcond|If the player does not have the talisman:}}\n"
        "*** '''Player:''' Okay, here you are.\n"
        "*** '''Alice:''' Well?\n"
        "*** {{tact|end}}\n"
        "* {{topt|No, prove who you are.}}\n"
        "** '''Alice:''' Your name is known to me.\n"
        "** '''Player:''' Okay, here you are.\n"
        "** {{tact|above}}"
    )
    value = update.gameplay_npc("A quest", update.parse_npc("A quest", raw))
    value["source"] = {"page": "Transcript:A quest", "revision": 1}
    enrich_records({}, {"A quest": value}, {}, update.clean, {})
    steps = value["variants"]["talking"]
    menu = next(node for node in steps if node.get("type") == "choice")
    proved = option(menu["options"], "No, prove who you are.")["steps"]

    assert proved[-1]["type"] == "jump"
    assert_both_branches(value, proved)


def test_the_generated_handover_after_the_proof_keeps_the_has_talisman_branch():
    dialogues = json.loads(
        (config.DOCS_PATH / "npc-dialogues.json").read_text(encoding="utf-8")
    )
    record = dialogues["Rune Mysteries"]
    menu = next(
        node for node in record["variants"][VARIANT] if node.get("type") == "choice"
    )
    refused = option(menu["options"], "No, I'll only give it to Sedridor.")["steps"]
    inner = next(node for node in refused if node.get("type") == "choice")
    proved = option(inner["options"], "No, I don't think you are Sedridor.")["steps"]

    assert_both_branches(record, proved)
