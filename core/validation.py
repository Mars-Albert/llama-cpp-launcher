# -*- coding: utf-8 -*-
"""Cross-parameter rules that make llama-server refuse to start.

llama-server validates a few combinations while parsing arguments and exits
before a model is loaded. Checking the same rules here turns that into a
localized warning instead of a failed start. Keep this module Qt-free so the
rules are testable headless; MainWindow only maps the returned id to a
message.
"""

# Any of these carrying a value means a grammar constraint is active.
_GRAMMAR_KEYS = ("grammar", "grammar_file", "json_schema", "json_schema_file")


def startup_conflicts(values):
    """Return conflict ids for the given params dict (empty = no conflict).

    ignore_eos_grammar
        llama.cpp #32377 (b10825+) rejects --ignore-eos together with
        --grammar / --grammar-file / --json-schema / --json-schema-file:
        "error: --ignore-eos is not supported with --grammar or --json-schema".
    """
    conflicts = []
    if values.get("ignore_eos") and any(values.get(k) for k in _GRAMMAR_KEYS):
        conflicts.append("ignore_eos_grammar")
    return conflicts
