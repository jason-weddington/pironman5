"""Tests for variant config integrity."""

import sys
import os
import re
import ast

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from pironman5.variants.pironman5 import Pironman5
from pironman5.variants.pironman5_max import Pironman5Max
from pironman5.variants.pironman5_mini import Pironman5Mini
from pironman5.variants.pironman5_nas import Pironman5NAS
from pironman5.variants.pironman5_ups import Pironman5UPS
from pironman5.variants.pironman5_pro_max import Pironman5ProMax

ALL_VARIANTS = [Pironman5, Pironman5Max, Pironman5Mini, Pironman5NAS, Pironman5UPS, Pironman5ProMax]
VARIANTS_WITH_RGB = [v for v in ALL_VARIANTS if 'rgb_color' in v.SYSTEM_DEFAULT_CONFIG]


class TestRgbColorPrefix:
    """All variant default rgb_color values must be stored with a '#' prefix."""

    def test_all_rgb_colors_have_hash_prefix(self):
        for variant in VARIANTS_WITH_RGB:
            color = variant.SYSTEM_DEFAULT_CONFIG['rgb_color']
            assert color.startswith('#'), (
                f"{variant.NAME} rgb_color={color!r} missing '#' prefix"
            )

    def test_all_rgb_colors_are_valid_hex(self):
        for variant in VARIANTS_WITH_RGB:
            color = variant.SYSTEM_DEFAULT_CONFIG['rgb_color']
            bare = color.lstrip('#')
            assert len(bare) == 6, (
                f"{variant.NAME} rgb_color={color!r} is not 6 hex chars after '#'"
            )
            int(bare, 16)  # raises ValueError if not valid hex

    def test_at_least_some_variants_have_rgb(self):
        """Sanity check: we expect multiple variants to define rgb_color."""
        assert len(VARIANTS_WITH_RGB) >= 4


class TestPironman5MaxConfig:
    """Verify the Max variant config after the duplicate key fix."""

    def test_oled_sleep_timeout_value(self):
        """After removing the duplicate, oled_sleep_timeout should be 10."""
        assert Pironman5Max.SYSTEM_DEFAULT_CONFIG['oled_sleep_timeout'] == 10

    def test_no_duplicate_keys_in_source(self):
        """
        Parse the source file AST to verify no duplicate keys in the
        SYSTEM_DEFAULT_CONFIG dict literal. Python silently takes the last
        value for duplicate keys, so we must check the source directly.
        """
        source_path = os.path.join(
            os.path.dirname(__file__), '..', 'pironman5', 'variants', 'pironman5_max.py'
        )
        with open(source_path) as f:
            tree = ast.parse(f.read())

        for node in ast.walk(tree):
            if not isinstance(node, ast.Dict):
                continue
            keys = []
            for key in node.keys:
                if isinstance(key, ast.Constant):
                    keys.append(key.value)
            duplicates = [k for k in keys if keys.count(k) > 1]
            assert not duplicates, (
                f"Duplicate keys found in dict literal: {set(duplicates)}"
            )

    def test_expected_key_count(self):
        """Verify the config has the expected number of keys (no silent dedup)."""
        config = Pironman5Max.SYSTEM_DEFAULT_CONFIG
        expected_keys = {
            'data_interval', 'database_retention_days', 'enable_history',
            'rgb_color', 'rgb_brightness', 'rgb_style', 'rgb_speed',
            'rgb_enable', 'rgb_led_count', 'rgb_led_count_min',
            'temperature_unit', 'oled_enable', 'oled_rotation',
            'oled_sleep_timeout', 'oled_pages',
            'gpio_fan_pin', 'gpio_fan_mode', 'gpio_fan_led', 'gpio_fan_led_pin',
        }
        assert set(config.keys()) == expected_keys


class TestAllVariantsBasicIntegrity:
    """Basic checks that apply to all variants."""

    def test_all_have_required_attributes(self):
        for variant in ALL_VARIANTS:
            assert hasattr(variant, 'NAME'), f"{variant} missing NAME"
            assert hasattr(variant, 'ID'), f"{variant} missing ID"
            assert hasattr(variant, 'PERIPHERALS'), f"{variant} missing PERIPHERALS"
            assert hasattr(variant, 'SYSTEM_DEFAULT_CONFIG'), f"{variant} missing SYSTEM_DEFAULT_CONFIG"
            assert hasattr(variant, 'DT_OVERLAYS'), f"{variant} missing DT_OVERLAYS"

    def test_peripherals_is_list(self):
        for variant in ALL_VARIANTS:
            assert isinstance(variant.PERIPHERALS, list), (
                f"{variant.NAME} PERIPHERALS should be a list"
            )

    def test_config_is_dict(self):
        for variant in ALL_VARIANTS:
            assert isinstance(variant.SYSTEM_DEFAULT_CONFIG, dict), (
                f"{variant.NAME} SYSTEM_DEFAULT_CONFIG should be a dict"
            )
