"""The summary's number and code check (leo/graph/summary_tokens.py), fix round:
dash variants, number words, spaces inside codes; no model, no leo_data/."""

from leo.graph.summary_tokens import altered_tokens, known_tokens


# En dash, em dash and hyphen are the same, in either text.
def test_dash_variants_are_equal():
    assert altered_tokens("- Check-in 1:30–2:30 pm.", "Hotel check-in, 1:30-2:30 pm") == []
    assert altered_tokens("- Mehendi 2-4 baje.", "Mehendi 2–4 baje hai.") == []
    assert altered_tokens("- Mehendi 2—4.", "Mehendi 2–4 baje hai.") == []


# Numbers said as Hindi words allow their digits.
def test_number_words_allow_digits():
    assert altered_tokens("- Stay duration: 3 days.", "Hum log teen din rukenge.") == []
    assert altered_tokens("- 4 people are going.", "Hum chaar log ja rahe hain.") == []
    assert altered_tokens("- Gift budget 5000.", "gift ke liye paanch hazaar rakhne hain") == []


# A code split by a space is also allowed without it.
def test_spaces_inside_codes_ignored():
    assert altered_tokens("- Flight 6E2134 from Pune.", "The flight is 6E 2134 from Pune.") == []
    assert altered_tokens("- Flight 6E 2134.", "The flight is 6E 2134 from Pune.") == []


# Real changes are still caught: a dash put inside a number, a changed digit.
def test_altered_codes_still_caught():
    source = "Train 12956, hotel HX4471, teen din."
    assert altered_tokens("- Train number: 1295-6.", source) == [("- Train number: 1295-6.", "1295-6")]
    assert altered_tokens("- Hotel HX4476.", source) == [("- Hotel HX4476.", "HX4476")]
    assert "1295" not in known_tokens(source)
