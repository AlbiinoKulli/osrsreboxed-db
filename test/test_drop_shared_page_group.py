"""The Forthos monsters' three tattered pages are one 1/N drop, not three rolls."""

import json
from fractions import Fraction
from pathlib import Path

import pytest

from osrsreboxed import items_api
from scripts.drops import drops_tables, drops_wikitext

PAGE_IDS = {23510, 23512, 23514}


@pytest.fixture(scope="module")
def corpus():
    root = Path(__file__).parents[1]
    pages = json.loads(
        (root / "data/monsters/monsters-wiki-page-text.json").read_text(encoding="utf8")
    )
    return pages, drops_tables.ItemIdLookup(items_api.load())


def exported(corpus, title):
    pages, items = corpus
    return [
        drops_tables.build_table_json(
            drops_tables.build_table_spec(title, table, items)
        )
        for table in drops_wikitext.parse_all_drop_tables(pages[title])
    ]


@pytest.mark.parametrize(
    "title,access",
    [
        ("Baby red dragon", 25),
        ("Red dragon", 10),
        ("Sarachnis", 5),
        ("Temple Spider", 30),
        ("Undead Druid", 20),
    ],
)
def test_the_pages_share_one_exclusive_access(corpus, title, access):
    groups = []
    for table in exported(corpus, title):
        assert not PAGE_IDS & {row.get("item_id") for row in table["tertiary"]}
        groups += table.get("tertiary_groups") or []
    assert len(groups) == 1
    (group,) = groups
    assert group["type"] == "exclusive"
    assert group["source_access"] == {"weight": 1, "out_of": access}
    assert {row["item_id"] for row in group["entries"]} == PAGE_IDS
    assert sum(
        Fraction(row["weight"], row["out_of"]) for row in group["entries"]
    ) == Fraction(1, access)
