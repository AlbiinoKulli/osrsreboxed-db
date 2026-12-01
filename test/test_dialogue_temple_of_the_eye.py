"""Temple of the Eye's one-time teleport reminder and closing report.

The Wiki writes each "{{tact|above}}" under the reminder's "Yes."/"No." at the options'
own depth, which split the menu in two and left "Yes." empty. The closing report's
"accidentally" is the wording revision 242 captures send, there and in the post-quest talk.
"""

import json

import config
from scripts.dialogues.update import group_options

PAGE = "Temple of the Eye"
VARIANT = (
    "help-from-some-wizards-talking-to-wizard-persten-again-before-using-the-"
    "one-time-teleport"
)


def load(name):
    return json.loads((config.DOCS_PATH / name).read_text(encoding="utf-8"))


def called(record, option):
    jump = option["steps"][0]
    assert jump["type"] == "jump"
    return record["branches"][jump["steps"][0]["branch"]]


def test_both_teleport_answers_lead_somewhere():
    record = load("npc-dialogues.json")[PAGE]
    has_incantation = record["variants"][VARIANT][2]["steps"]
    menu = has_incantation[-1]
    assert has_incantation[-1] is menu and menu["type"] == "choice"
    assert [option["text"] for option in menu["options"]] == ["Yes.", "No."]

    teleport = called(record, menu["options"][0])
    assert [step["type"] for step in teleport] == ["action"]
    assert teleport[0]["id"] == "ZOWKkY"

    walk = called(record, menu["options"][1])
    assert walk[0] == {"player": "I think I'll walk."}
    assert walk[-1] == {"type": "end"}


def test_same_depth_jumps_stay_with_their_options():
    nodes = [
        {"type": "menu", "text": "Teleport?"},
        {"type": "option", "text": "Yes."},
        {"type": "jump", "reference": "above"},
        {"type": "option", "text": "No."},
        {"type": "jump", "reference": "above"},
    ]
    (menu,) = group_options(nodes)
    assert [option["text"] for option in menu["options"]] == ["Yes.", "No."]
    assert all(
        [step["type"] for step in option["steps"]] == ["jump"]
        for option in menu["options"]
    )


def test_a_jump_after_an_ordinary_menu_stays_after_it():
    nodes = [
        {"type": "menu", "text": "Which?"},
        {"type": "option", "text": "One."},
        {"type": "option", "text": "Two."},
        {"type": "jump", "reference": "above"},
    ]
    menu, jump = group_options(nodes)
    assert [option["text"] for option in menu["options"]] == ["One.", "Two."]
    assert jump["type"] == "jump"


def test_accidentally_is_spelled_as_revision_242_sends_it():
    records = load("npc-dialogues.json")
    temple = json.dumps(records[PAGE])
    assert "until Persten accidentally opened it again" in temple
    mage = json.dumps(records["Mage of Zamorak"])
    for text in (temple, mage):
        assert "we accidentally managed to open" in text
        assert "accidently" not in text
    assert "Z.M.I. accidentally opening abyssal rifts" in mage
