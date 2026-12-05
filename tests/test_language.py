
import json
import locale
from pathlib import Path

import pytest

from language_manager import LanguageManager


@pytest.fixture
def lm(tmp_path, monkeypatch):
    config_file = tmp_path / "settings.json"

    monkeypatch.setattr(
        LanguageManager,
        "CONFIG_FILE",
        str(config_file)
    )

    original_locale = locale.setlocale(locale.LC_ALL)

    try:
        yield LanguageManager()
    finally:
        locale.setlocale(locale.LC_ALL, original_locale)


# LANG-01: Missing configuration
def test_missing_config(lm):
    assert lm.load_config() == "en"


# LANG-02: Load saved language
def test_load_saved_language(lm):
    Path(lm.CONFIG_FILE).write_text(
        '{"language": "tr"}',
        encoding="utf-8"
    )

    assert lm.load_config() == "tr"


# LANG-03: Corrupted JSON
def test_corrupted_config(lm):
    Path(lm.CONFIG_FILE).write_text(
        "{invalid json",
        encoding="utf-8"
    )

    assert lm.load_config() == "en"


# LANG-04: Missing language key
def test_missing_language_key(lm):
    Path(lm.CONFIG_FILE).write_text(
        "{}",
        encoding="utf-8"
    )

    assert lm.load_config() == "en"


# LANG-05: Save configuration
def test_save_config(lm):
    lm.save_config("de")

    with open(lm.CONFIG_FILE, encoding="utf-8") as f:
        config = json.load(f)

    assert config == {"language": "de"}


# LANG-06: Change active language
def test_change_language(lm):
    lm.change_language("tr")

    assert lm.current_lang == "tr"
    assert lm.load_config() == "tr"


# LANG-07: Language persistence
def test_language_persistence(lm):
    lm.change_language("de")

    new_manager = LanguageManager()

    assert new_manager.current_lang == "de"


# LANG-08: Missing translation file
def test_missing_translation(lm):
    lm.load_language("nonexistent_language")

    assert lm.get_text("Login") == "Login"


# LANG-09: Turkish translation
def test_turkish_translation(lm):
    lm.change_language("tr")

    assert lm.get_text("Login") == "Giriş Yap"


# LANG-10: German translation
def test_german_translation(lm):
    lm.change_language("de")

    assert lm.get_text("Login") == "Anmelden"
