"""Garden of Tranquillity as live sends it (RSProx revision 243).

Queen Ellamaria says "One suggests" where the Wiki transcript has "One suggest", and
inspecting each of the seven palace patches gets its own line, as the two plantpots do.
"""

import json

import config

PAGE = "Garden of Tranquillity"
PATCH_LINES = {
    "gtIDel": ("delphinium patch", "I want you to grow delphiniums there."),
    "gtISnw": ("snowdrop patch", "I want you to grow snowdrops there."),
    "gtIVin": ("vine patch", "I want you to grow Burthorpe Vine there."),
    "gtITre": ("white tree patch", "I want you to grow a White Tree there."),
    "gtIRsP": ("pink rosebush patch", "I want you to grow a pink rosebush there."),
    "gtIRsR": ("red rosebush patch", "I want you to grow a red rosebush there."),
    "gtIRsW": ("white rosebush patch", "I want you to grow a white rosebush there."),
}


def record():
    data = json.loads(
        (config.DOCS_PATH / "npc-dialogues.json").read_text(encoding="utf-8")
    )
    return data[PAGE]


def texts(value):
    if isinstance(value, dict):
        for key, child in value.items():
            if key == "text" and isinstance(child, str):
                yield child
            else:
                yield from texts(child)
    elif isinstance(value, list):
        for child in value:
            yield from texts(child)


def test_ellamaria_says_one_suggests():
    lines = list(texts(record()))
    assert not any("One suggest you" in line for line in lines)
    assert any(
        line.startswith("One suggests you learn a little patience.") for line in lines
    )


def test_each_palace_patch_has_its_inspect_line():
    pots = record()["variants"]["starting-off-inspecting-the-plantpots"]
    assert [node["id"] for node in pots[:2]] == ["ED_1a4", "rR0Uxm"]
    added = {node["id"]: node for node in pots[2:]}
    assert list(added) == list(PATCH_LINES)
    for node_id, (patch, line) in PATCH_LINES.items():
        node = added[node_id]
        assert node["type"] == "condition"
        assert node["text"] == f"If the player inspects the {patch}:"
        speech, end = node["steps"]
        assert (speech["type"], speech["speaker"], speech["text"]) == (
            "line",
            "Queen Ellamaria",
            line,
        )
        assert end == {"type": "end"}
