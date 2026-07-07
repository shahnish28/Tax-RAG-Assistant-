"""Tests for rule_engine/section_mapper.py"""
from __future__ import annotations

import pytest

from rule_engine.section_mapper import applicable_act, map_section, all_mappings


class TestMapSection:
    def test_80c_to_2025(self):
        result = map_section("80C", from_act="1961", to_act="2025")
        assert result is not None
        assert result != "80C"  # should be a 2025 section number

    def test_reverse_mapping(self):
        s2025 = map_section("80C", from_act="1961", to_act="2025")
        assert s2025 is not None
        s1961 = map_section(s2025, from_act="2025", to_act="1961")
        assert s1961 is not None
        assert s1961.upper() == "80C"

    def test_same_act_identity(self):
        assert map_section("80C", from_act="1961", to_act="1961") == "80C"
        assert map_section("123", from_act="2025", to_act="2025") == "123"

    def test_unknown_section_returns_none(self):
        result = map_section("99ZZZ", from_act="1961", to_act="2025")
        assert result is None

    def test_invalid_act_versions(self):
        with pytest.raises(ValueError):
            map_section("80C", from_act="1961", to_act="2030")

    def test_case_insensitive(self):
        r1 = map_section("80c", from_act="1961", to_act="2025")
        r2 = map_section("80C", from_act="1961", to_act="2025")
        assert r1 == r2

    def test_multiple_mapped_sections(self):
        for sec in ["80D", "80TTA", "87A"]:
            r = map_section(sec, from_act="1961", to_act="2025")
            assert r is not None, f"Expected mapping for {sec}"


class TestApplicableAct:
    def test_ay2024_25_uses_1961(self):
        assert applicable_act("AY2024-25") == "1961"

    def test_ay2025_26_uses_1961(self):
        assert applicable_act("AY2025-26") == "1961"

    def test_ay2026_27_uses_2025(self):
        assert applicable_act("AY2026-27") == "2025"

    def test_ay2027_28_uses_2025(self):
        assert applicable_act("AY2027-28") == "2025"

    def test_invalid_prefix_raises(self):
        with pytest.raises(ValueError, match="must start with 'AY'"):
            applicable_act("FY2025-26")  # wrong prefix

    def test_unparseable_year_raises(self):
        with pytest.raises(ValueError):
            applicable_act("AYxxxx-yy")  # non-numeric year part


class TestAllMappings:
    def test_returns_list(self):
        mappings = all_mappings()
        assert isinstance(mappings, list)
        assert len(mappings) >= 10

    def test_each_entry_has_required_fields(self):
        for entry in all_mappings():
            assert "section_1961" in entry
            assert "section_2025" in entry
            assert "verified" in entry
