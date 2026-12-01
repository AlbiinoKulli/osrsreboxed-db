"""An {{anchor}} on a menu line names the menu, so a "same as above" can point at it."""

from scripts.dialogues.update import group_options


def test_a_menu_keeps_its_anchor():
    nodes = [
        {"type": "menu", "text": "Which?", "_anchors": ["drinks"]},
        {"type": "option", "text": "One."},
        {"type": "option", "text": "Two."},
    ]
    (menu,) = group_options(nodes)
    assert menu["_anchors"] == ["drinks"]


def test_an_options_anchor_stays_on_the_option():
    nodes = [{"type": "option", "text": "One.", "_anchors": ["first"]}]
    (menu,) = group_options(nodes)
    assert "_anchors" not in menu
    assert menu["options"][0]["_anchors"] == ["first"]
