"""A ``{{DropsLine}}`` with its own ``dropversion`` belongs only to that infobox version.

Damis' page gives the Shadow diamond ``dropversion=Second form``, but both forms got the
table, so the first form (682) dropped a diamond too. Goblin (Goblin Village) likewise gave
Red goblin mail to the green goblins and Green goblin mail to the red ones.
"""

import json
from pathlib import Path

from scripts.drops import drops_wikitext

DATA = Path(__file__).parents[1] / "data"

TWO_FORMS = """{{Infobox Monster
|version1 = First form
|version2 = Second form
|dropversion1 =
|dropversion2 = Second form
|id1 = 682
|id2 = 683
}}
==Drops==
{{DropsTableHead}}
{{DropsLine|name=Shadow diamond|quantity=1|rarity=Always|dropversion=Second form}}
{{DropsTableBottom}}
"""

TWO_COLOURS = """{{Infobox Monster
|version1 = Red
|version2 = Green
|dropversion1 = Red
|dropversion2 = Green
|id1 = 1,2
|id2 = 3
}}
==Drops==
{{DropsTableHead}}
{{DropsLine|name=Bones|quantity=1|rarity=Always}}
{{DropsLine|name=Red goblin mail|quantity=1|rarity=1/8|dropversion=Red}}
{{DropsLine|name=Green goblin mail|quantity=1|rarity=1/8|dropversion=Green}}
{{DropsTableBottom}}
"""

# Ancient Zygomite: the second infobox is the Ancient Fungi, an NPC with no version at all.
UNVERSIONED_SIBLING = """{{Switch infobox
|item1=
{{Infobox Monster
|dropversion = Varlamore,Fossil Island
|id = 7797
}}
|item2=
{{Infobox NPC
|id = 8690,8691
}}
}}
==Drops==
{{DropsTableHead}}
{{DropsLine|name=Bones|quantity=1|rarity=Always}}
{{DropsLine|name=Calcite|quantity=1|rarity=1/8|dropversion=Fossil Island}}
{{DropsTableBottom}}
"""


def tables(wikitext):
    return [
        (table.drop_variant, table.npc_ids, [drop.name for drop in table.drops])
        for table in drops_wikitext.parse_all_drop_tables(wikitext)
    ]


def test_a_version_without_the_row_and_no_other_row_gets_no_table():
    assert tables(TWO_FORMS) == [("", [683], ["Shadow diamond"])]


def test_each_version_keeps_its_own_rows_and_the_shared_ones():
    assert tables(TWO_COLOURS) == [
        ("Red", [1, 2], ["Bones", "Red goblin mail"]),
        ("Green", [3], ["Bones", "Green goblin mail"]),
    ]


def test_an_id_no_version_names_keeps_every_row():
    assert tables(UNVERSIONED_SIBLING) == [
        ("", [7797, 8690, 8691], ["Bones", "Calcite"])
    ]


def test_an_empty_numbered_dropversion_does_not_read_the_next_line():
    assert drops_wikitext.parse_drop_version_names(TWO_FORMS) == ["Second form"]


def test_cached_damis_page_gives_the_diamond_to_the_second_form_only():
    with open(DATA / "monsters" / "monsters-wiki-page-text.json") as page_file:
        page = json.load(page_file)["Damis"]
    assert tables(page) == [("", [683], ["Shadow diamond"])]
