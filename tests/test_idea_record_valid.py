import json

import pytest

from tests.support.fixtures import valid_idea
from venture_engine.idea_record_valid import assert_valid_idea_record


def test_accepts_valid_idea_record():
    value = json.dumps(valid_idea())
    obj = assert_valid_idea_record(value)
    assert obj["title"] == "Uber for dog grooming"


def test_rejects_invalid_json():
    with pytest.raises(AssertionError, match="not valid JSON"):
        assert_valid_idea_record('{"idea_id": "x"')


def test_rejects_top_level_array():
    with pytest.raises(AssertionError, match="top-level JSON object"):
        assert_valid_idea_record("[]")


def test_rejects_missing_required_key():
    data = valid_idea()
    del data["promise"]
    with pytest.raises(AssertionError, match="missing required keys"):
        assert_valid_idea_record(data)


def test_rejects_customer_not_list_of_strings():
    data = valid_idea()
    data["customer"] = "dog owners"
    with pytest.raises(AssertionError, match="customer"):
        assert_valid_idea_record(data)


def test_rejects_guesses_not_object():
    data = valid_idea()
    data["guesses"] = "high"
    with pytest.raises(AssertionError, match="guesses"):
        assert_valid_idea_record(data)


def test_rejects_missing_urgency_guess():
    data = valid_idea()
    del data["guesses"]["urgency_guess"]
    with pytest.raises(AssertionError, match="urgency_guess"):
        assert_valid_idea_record(data)


def test_rejects_non_numeric_retention_guess():
    data = valid_idea()
    data["guesses"]["retention_guess"] = "high"
    with pytest.raises(AssertionError, match="retention_guess"):
        assert_valid_idea_record(data)
