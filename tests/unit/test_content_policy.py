from content_policy import ContentRule, approved_mute_edits, screen_transcript


def test_screening_uses_word_timestamps_and_stays_separate_from_ads():
    flags = screen_transcript([
        {"start": 10, "end": 20, "text": "A mild profanity appears here.", "words": [
            {"word": "A", "start": 10, "end": 10.2},
            {"word": "mild", "start": 10.3, "end": 10.6},
            {"word": "profanity", "start": 10.7, "end": 11.2},
        ]}
    ], [ContentRule("profanity", "language", "profanity", severity="high", action="mute")])

    assert len(flags) == 1
    assert flags[0].start == 10.7
    assert flags[0].end == 11.2
    assert flags[0].category == "language"


def test_literal_rules_are_case_insensitive_and_regex_is_opt_in():
    flags = screen_transcript(
        [{"start": 0, "end": 10, "text": "Politics and violence."}],
        [ContentRule("politics", "topic", "politics"),
         ContentRule("violence", "topic", r"violence|violent", is_regex=True)],
    )
    assert [flag.rule_id for flag in flags] == ["politics", "violence"]


def test_only_explicitly_approved_mute_flags_become_edits():
    flags = screen_transcript(
        [{"start": 1, "end": 3, "text": "bad word"}],
        [ContentRule("bad", "language", "bad", action="mute"),
         ContentRule("review", "topic", "word", action="flag")],
    )
    edits = approved_mute_edits(flags, {"bad"})
    assert edits == [{"start": 1.0, "end": 1.75, "mute": True,
                      "policy_rule_id": "bad", "category": "language"}]
