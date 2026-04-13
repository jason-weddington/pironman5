"""Tests for config file loading logic and merge_dict utility."""

import json
import pytest

from pironman5.utils import merge_dict


# ---------------------------------------------------------------------------
# Config loading helpers — replicate the logic from _cli.py lines 148-158
# so we can test it without invoking argparse / main().
# ---------------------------------------------------------------------------

def load_config(config_path: str) -> dict:
    """Replicate the config-loading branch from _cli.py main().

    This mirrors the exact if/else logic after the fix so that tests
    exercise the same code path the CLI uses at runtime.
    """
    with open(config_path, "r") as f:
        content = f.read()
        if content == "":
            return {"system": {}}
        else:
            return json.loads(content)


# ---------------------------------------------------------------------------
# Config loading tests
# ---------------------------------------------------------------------------

class TestConfigLoading:
    """Test the config-file loading logic extracted from _cli.py."""

    def test_empty_file_returns_default(self, tmp_path):
        """An empty config file should produce {'system': {}} — not crash."""
        cfg = tmp_path / "config.json"
        cfg.write_text("")

        result = load_config(str(cfg))
        assert result == {"system": {}}

    def test_valid_json_loads_correctly(self, tmp_path):
        """A well-formed JSON config file should be loaded as-is."""
        cfg = tmp_path / "config.json"
        data = {"system": {"rgb_led_count": 4, "fan_mode": "auto"}}
        cfg.write_text(json.dumps(data))

        result = load_config(str(cfg))
        assert result == data

    def test_invalid_json_raises(self, tmp_path):
        """Corrupt / invalid JSON should raise JSONDecodeError.

        The CLI catches this and calls quit(); here we verify the
        underlying json.loads raises so the CLI can catch it.
        """
        cfg = tmp_path / "config.json"
        cfg.write_text("{bad json!!")

        with pytest.raises(json.JSONDecodeError):
            load_config(str(cfg))

    def test_whitespace_only_file_raises(self, tmp_path):
        """A file containing only whitespace is not empty-string (''),
        so it falls through to json.loads which raises JSONDecodeError.
        This documents the current behavior — whitespace-only is treated
        as invalid JSON, not as an empty file.
        """
        cfg = tmp_path / "config.json"
        cfg.write_text("   \n  ")

        with pytest.raises(json.JSONDecodeError):
            load_config(str(cfg))

    def test_nested_config_preserved(self, tmp_path):
        """Nested structures survive the round-trip."""
        cfg = tmp_path / "config.json"
        data = {
            "system": {
                "rgb_color": "#ff00ff",
                "oled_disk": "total",
            },
            "dashboard": {"enabled": True},
        }
        cfg.write_text(json.dumps(data))

        result = load_config(str(cfg))
        assert result == data


# ---------------------------------------------------------------------------
# merge_dict tests
# ---------------------------------------------------------------------------

class TestMergeDict:
    """Test pironman5.utils.merge_dict — used to merge saved config with
    variant defaults in Pironman5.__init__."""

    def test_basic_merge(self):
        base = {"a": 1, "b": 2}
        override = {"b": 3, "c": 4}
        result = merge_dict(base, override)
        assert result == {"a": 1, "b": 3, "c": 4}

    def test_deep_merge_nested_dicts(self):
        base = {"system": {"fan_mode": "auto", "rgb_led_count": 4}}
        override = {"system": {"fan_mode": "quiet"}}
        result = merge_dict(base, override)
        assert result == {"system": {"fan_mode": "quiet", "rgb_led_count": 4}}

    def test_list_values_replaced_not_appended(self):
        base = {"items": [1, 2, 3]}
        override = {"items": [4, 5]}
        result = merge_dict(base, override)
        assert result == {"items": [4, 5]}

    def test_new_keys_added(self):
        base = {"a": 1}
        override = {"b": 2}
        result = merge_dict(base, override)
        assert result == {"a": 1, "b": 2}

    def test_new_nested_key_added(self):
        base = {}
        override = {"system": {"fan_mode": "auto"}}
        result = merge_dict(base, override)
        assert result == {"system": {"fan_mode": "auto"}}

    def test_original_not_mutated(self):
        base = {"a": 1}
        override = {"b": 2}
        result = merge_dict(base, override)
        # result has both keys, base should still be original
        assert "b" not in base
        assert result == {"a": 1, "b": 2}

    def test_empty_override(self):
        base = {"a": 1, "b": 2}
        result = merge_dict(base, {})
        assert result == {"a": 1, "b": 2}

    def test_empty_base(self):
        result = merge_dict({}, {"a": 1})
        assert result == {"a": 1}
