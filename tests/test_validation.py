# -*- coding: utf-8 -*-
"""Tests for core.validation — startup rules llama-server enforces itself."""
from core.validation import startup_conflicts


def test_no_conflict_without_ignore_eos():
    assert startup_conflicts({"grammar": "root ::= \"a\""}) == []
    assert startup_conflicts({"json_schema": '{"type": "object"}'}) == []


def test_no_conflict_without_grammar():
    assert startup_conflicts({"ignore_eos": True, "grammar": ""}) == []
    assert startup_conflicts({"ignore_eos": True}) == []


def test_ignore_eos_conflicts_with_every_grammar_source():
    # llama.cpp #32377: --ignore-eos is rejected with any grammar constraint.
    for key in ("grammar", "grammar_file", "json_schema", "json_schema_file"):
        assert startup_conflicts({"ignore_eos": True, key: "x"}) == [
            "ignore_eos_grammar"
        ], key


def test_empty_strings_do_not_trigger():
    values = {k: "" for k in
              ("grammar", "grammar_file", "json_schema", "json_schema_file")}
    values["ignore_eos"] = True
    assert startup_conflicts(values) == []
