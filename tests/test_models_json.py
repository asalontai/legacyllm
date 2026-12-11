import json
from pathlib import Path
from datetime import date

import pytest

_DATA = Path(__file__).parent.parent / "legacyllm" / "data"
with open(_DATA / "depricated.json", encoding="utf-8") as f:
    INDEX = json.load(f)


def test_providers_exist():
    assert "openai" in INDEX
    assert "anthropic" in INDEX
    assert "google" in INDEX

def test_each_entry_has_required_fields():
    for provider, models in INDEX.items():
        for model, entry in models.items():
            assert "replacement" in entry, f"{provider}/{model} missing 'replacement'"
            assert "deprecated_on" in entry, f"{provider}/{model} missing 'deprecated_on'"

def test_deprecated_on_is_valid_date():
    for provider, models in INDEX.items():
        for model, entry in models.items():
            try:
                date.fromisoformat(entry["deprecated_on"])
            except ValueError:
                assert False, f"{provider}/{model} has invalid date: {entry['deprecated_on']}"

def test_replacement_is_string():
    for provider, models in INDEX.items():
        for model, entry in models.items():
            assert isinstance(entry["replacement"], str), f"{provider}/{model} replacement is not a string"

def _reject_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        assert key not in seen, f"Duplicate JSON key found: {key}"
        seen[key] = value
    return seen


def test_no_duplicate_models():
    with open(_DATA / "depricated.json", encoding="utf-8") as f:
        json.load(f, object_pairs_hook=_reject_duplicates)


def test_reject_duplicates_catches_duplicate_keys():
    with pytest.raises(AssertionError, match="Duplicate JSON key"):
        json.loads('{"openai": {"gpt-4": {}, "gpt-4": {}}}', object_pairs_hook=_reject_duplicates)
