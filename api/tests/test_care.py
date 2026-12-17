import visitors
from care import notes, visit_sheet


def test_every_opposite_points_back():
    for s in notes.sentences():
        if s["opposite"]:
            assert notes.get(s["opposite"])["opposite"] == s["id"], s["id"]
        assert all(s[lang].strip() for lang in notes.LANGUAGES)


async def test_a_sentence_is_always_offered_with_its_opposite(model):
    model.means("lunch", "ಅವರು ಊಟ ಮಾಡಲೇ ಇಲ್ಲ", notes.get("had_lunch")["kn-IN"])
    out = await notes.suggest("ಅವರು ಊಟ ಮಾಡಲೇ ಇಲ್ಲ")
    assert [s["id"] for s in out["suggestions"]] == ["had_lunch", "skipped_lunch"]


async def test_nothing_fits_is_allowed(model):
    out = await notes.suggest("The parrot learned a new song.")
    assert out["nothing_fits"] and out["suggestions"] == []


async def test_the_visit_sheet_counts_from_the_log_and_hides_private_notes(pushes):
    home = await visitors.start()
    family_view = await visit_sheet.build(home, ("Family", "rahul"))
    assert family_view["medicines"] == {"taken": 55, "missed": 3, "source": "medicine log"}
    texts = [n["text"] for g in family_view["groups"] for n in g["notes"]]
    assert not any("घुटना बहुत दुखता" in t for t in texts)
    hers = await visit_sheet.build(home, ("Parent", home))
    assert any("घुटना बहुत दुखता" in n["text"] for g in hers["groups"] for n in g["notes"])
