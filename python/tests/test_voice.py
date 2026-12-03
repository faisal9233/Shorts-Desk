from shorts_worker.voice import find_espeak, parse_voice_table, select_female_english

TABLE = """
Pty Language       Age/Gender VoiceName          File                 Other Languages
 2  en-us           --/M      English_(America)  gmw/en-US            (en 3)
 5  en-us           --/F      us-mbrola-1        mb/mb-us1            (en 8)
 5  variant         --/F      female2            !v/f2
 5  variant         70/F      female1            !v/f1
 5  variant         --/M      male2              !v/m2
"""


def test_parser_reads_gender():
    rows = parse_voice_table(TABLE)
    female = [row for row in rows if row.gender == "F"]
    assert [row.name for row in female] == ["us-mbrola-1", "female2", "female1"]
    assert female[2].age == 70


def test_installed_voice_is_female_english():
    binary = find_espeak()
    assert binary
    selected = select_female_english(binary)
    assert selected.gender == "F"
    assert selected.language.startswith("en")
    assert selected.name.lower().startswith("female") or selected.file.startswith("gmw/")
    assert "+" in selected.voice_id or selected.file.startswith("gmw/")
    assert not selected.name.lower().startswith("male")
