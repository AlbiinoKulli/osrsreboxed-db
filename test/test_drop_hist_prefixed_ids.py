"""An infobox id list that opens with a non-numeric token still yields its npc ids."""

from scripts.drops.drops_wikitext import parse_npc_ids

ALOMONE = """{{Infobox Monster
|name = Alomone
|id = hist1204,12092,12093,12094,11976
|combat = 13
}}
==Drops==
"""


def test_hist_prefixed_bare_id_list_keeps_numeric_ids():
    assert parse_npc_ids(ALOMONE) == [11976, 12092, 12093, 12094]


def test_plain_bare_id_list_unchanged():
    assert parse_npc_ids("{{Infobox Monster\n|id = 3029,3030\n}}") == [3029, 3030]


def test_bare_id_list_with_trailing_comment_keeps_last_id():
    assert parse_npc_ids(
        "{{Infobox Monster\n|id = 7700,7704,10623<!--10623 in [[X]]-->\n}}"
    ) == [7700, 7704, 10623]
    assert parse_npc_ids(
        "{{Infobox Monster\n|id = 12058,12059 <!--IDs 12025, 12026-->\n}}"
    ) == [12058, 12059]
