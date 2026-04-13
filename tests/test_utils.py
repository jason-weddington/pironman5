"""Tests for pironman5.utils functions."""

import sys
import os

# Add project root to path so we can import pironman5.utils directly
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from pironman5.utils import hex_to_rgb, merge_dict, constrain, is_included, has_common_items


# --- hex_to_rgb ---

class TestHexToRgb:
    def test_bare_hex(self):
        assert hex_to_rgb("0a1aff") == (10, 26, 255)

    def test_with_hash_prefix(self):
        assert hex_to_rgb("#0a1aff") == (10, 26, 255)

    def test_black(self):
        assert hex_to_rgb("000000") == (0, 0, 0)
        assert hex_to_rgb("#000000") == (0, 0, 0)

    def test_white(self):
        assert hex_to_rgb("ffffff") == (255, 255, 255)
        assert hex_to_rgb("#ffffff") == (255, 255, 255)

    def test_uppercase(self):
        assert hex_to_rgb("FF00AB") == (255, 0, 171)
        assert hex_to_rgb("#FF00AB") == (255, 0, 171)

    def test_mixed_case(self):
        assert hex_to_rgb("fF3dBe") == (255, 61, 190)

    def test_primary_colors(self):
        assert hex_to_rgb("ff0000") == (255, 0, 0)
        assert hex_to_rgb("00ff00") == (0, 255, 0)
        assert hex_to_rgb("0000ff") == (0, 0, 255)


# --- merge_dict ---

class TestMergeDict:
    def test_flat_merge(self):
        result = merge_dict({"a": 1}, {"b": 2})
        assert result == {"a": 1, "b": 2}

    def test_override_scalar(self):
        result = merge_dict({"a": 1}, {"a": 2})
        assert result == {"a": 2}

    def test_nested_dict_merge(self):
        d1 = {"system": {"rgb_color": "#0a1aff", "rgb_brightness": 100}}
        d2 = {"system": {"rgb_color": "#ff0000"}}
        result = merge_dict(d1, d2)
        assert result["system"]["rgb_color"] == "#ff0000"
        assert result["system"]["rgb_brightness"] == 100

    def test_nested_dict_new_key(self):
        d1 = {"system": {"a": 1}}
        d2 = {"system": {"b": 2}}
        result = merge_dict(d1, d2)
        assert result["system"] == {"a": 1, "b": 2}

    def test_new_nested_dict(self):
        d1 = {"a": 1}
        d2 = {"system": {"b": 2}}
        result = merge_dict(d1, d2)
        assert result == {"a": 1, "system": {"b": 2}}

    def test_list_override(self):
        d1 = {"pages": ["a", "b"]}
        d2 = {"pages": ["c"]}
        result = merge_dict(d1, d2)
        assert result["pages"] == ["c"]

    def test_list_new_key(self):
        d1 = {"a": 1}
        d2 = {"pages": ["x", "y"]}
        result = merge_dict(d1, d2)
        assert result["pages"] == ["x", "y"]

    def test_does_not_mutate_dict2(self):
        d1 = {"a": 1}
        d2 = {"b": 2}
        d2_copy = d2.copy()
        merge_dict(d1, d2)
        assert d2 == d2_copy

    def test_empty_dicts(self):
        assert merge_dict({}, {}) == {}
        assert merge_dict({"a": 1}, {}) == {"a": 1}
        assert merge_dict({}, {"a": 1}) == {"a": 1}


# --- constrain ---

class TestConstrain:
    def test_within_range(self):
        assert constrain(50, 0, 100) == 50

    def test_below_min(self):
        assert constrain(-10, 0, 100) == 0

    def test_above_max(self):
        assert constrain(200, 0, 100) == 100

    def test_at_min(self):
        assert constrain(0, 0, 100) == 0

    def test_at_max(self):
        assert constrain(100, 0, 100) == 100

    def test_float_values(self):
        assert constrain(1.5, 0.0, 1.0) == 1.0
        assert constrain(-0.5, 0.0, 1.0) == 0.0


# --- is_included / has_common_items ---

class TestIsIncluded:
    def test_string_in_list(self):
        assert is_included(["a", "b", "c"], "b") is True

    def test_string_not_in_list(self):
        assert is_included(["a", "b", "c"], "d") is False

    def test_list_intersection(self):
        assert is_included(["a", "b", "c"], ["b", "d"]) is True

    def test_list_no_intersection(self):
        assert is_included(["a", "b"], ["c", "d"]) is False

    def test_non_string_non_list_returns_false(self):
        assert is_included(["a", "b"], 42) is False

    def test_empty_list_target(self):
        assert is_included(["a", "b"], []) is False

    def test_empty_source_list(self):
        assert is_included([], "a") is False


class TestHasCommonItems:
    def test_common(self):
        assert has_common_items([1, 2], [2, 3]) is True

    def test_no_common(self):
        assert has_common_items([1, 2], [3, 4]) is False

    def test_empty(self):
        assert has_common_items([], [1]) is False


# --- RGB color normalization (pattern from _cli.py) ---

def normalize_rgb_color(color_input):
    """
    Reproduce the RGB color normalization logic from _cli.py lines 239-250.
    Returns the normalized color string (with # prefix) or None if invalid.
    """
    color = color_input.lstrip('#')
    if len(color) != 6:
        return None
    try:
        int(color[0:2], 16)
        int(color[2:4], 16)
        int(color[4:6], 16)
    except ValueError:
        return None
    return f"#{color}"


class TestRgbColorNormalization:
    def test_bare_hex(self):
        assert normalize_rgb_color("00aabb") == "#00aabb"

    def test_with_hash(self):
        assert normalize_rgb_color("#00aabb") == "#00aabb"

    def test_uppercase(self):
        assert normalize_rgb_color("#FF00FF") == "#FF00FF"

    def test_too_short(self):
        assert normalize_rgb_color("abc") is None

    def test_too_long(self):
        assert normalize_rgb_color("00aabbcc") is None

    def test_invalid_hex_chars(self):
        assert normalize_rgb_color("gghhii") is None

    def test_empty_string(self):
        assert normalize_rgb_color("") is None

    def test_hash_only(self):
        assert normalize_rgb_color("#") is None

    def test_multiple_hashes_stripped(self):
        # lstrip('#') strips all leading # chars; "##00aabb" -> "00aabb" (6 chars, valid)
        assert normalize_rgb_color("##00aabb") == "#00aabb"
        # But "##0aabb" -> "0aabb" (5 chars, invalid)
        assert normalize_rgb_color("##0aabb") is None

    def test_result_always_has_hash_prefix(self):
        result = normalize_rgb_color("0a1aff")
        assert result is not None
        assert result.startswith("#")

    def test_idempotent_with_hash(self):
        """Passing a value that already has # should still produce valid output."""
        assert normalize_rgb_color("#0a1aff") == "#0a1aff"
