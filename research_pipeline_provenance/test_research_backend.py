"""Test offline di research_backend.py: nessuna chiamata a Claude.

Lancio: python test_research_backend.py (oppure pytest).
"""

import research_backend as b

GOOD_REPORT = """## Key findings summary
- Sales fell in 2024; estimates differ [EnergyWatch, 2025-06-03].

## Well-established findings
- Installation costs 8,000-14,000 euros [Consumer Energy Council, 2025-09-01].

## Contested findings
| Value | Period | Source | Date | Method note |
|---|---|---|---|---|
| -21% | 2024 | European Heat Pump Association | 2025-05-12 | 21 countries |
| -17% | 2024 | EnergyWatch | 2025-06-03 | 14 EU markets, Nordics excluded |

2024 sales fell, but the size of the drop depends on the markets counted [EnergyWatch, 2025-06-03].

## Changes over time
| Value | Period | Source | Date | Method note |
|---|---|---|---|---|
| 10% | 2023 | International Energy Agency | 2023-11-20 | building heating |
| 13% | 2026 | International Energy Agency | 2026-03-15 | building heating |

The share of building heating rose over three years [International Energy Agency, 2026-03-15].

## Coverage gaps
- Policy incentives: search timed out; only Italy's scheme was found [GSE (Italy), 2025-02-10].
"""


def test_search_returns_verbose_results_that_trimming_reduces():
    payload, is_error = b.web_search("heat pump sales Europe 2024")
    assert not is_error and len(payload["results"]) == 2
    assert len(payload["results"][0]) > 10
    trimmed = b.trim_search_results(payload)
    assert set(trimmed["results"][0]) == set(b.RELEVANT_FIELDS)


def test_policy_search_times_out_with_structured_context_and_partial_results():
    payload, is_error = b.web_search("heat pump incentives Europe")
    assert is_error and payload["failure_type"] == "timeout"
    assert payload["attempted_query"] == "heat pump incentives Europe"
    assert len(payload["partial_results"]) == 1 and payload["alternatives"]
    assert set(b.trim_search_results(payload)["partial_results"][0]) == set(b.RELEVANT_FIELDS)


def test_unknown_topic_is_a_valid_empty_result():
    payload, is_error = b.web_search("history of the bicycle")
    assert not is_error and payload["results"] == []


def test_fetch_document_carries_provenance():
    payload, _ = b.fetch_document("https://energywatch.example/heat-pump-slowdown")
    assert payload["publisher"] == "EnergyWatch" and payload["publication_date"] == "2025-06-03"


def test_check_report_accepts_a_report_that_follows_the_rules():
    assert all(b.check_report(GOOD_REPORT).values())


def test_check_report_catches_an_arbitrary_pick_and_a_fake_conflict():
    bad = GOOD_REPORT.replace("| -21% | 2024 | European Heat Pump Association | 2025-05-12 | 21 countries |\n", "")
    bad = bad.replace("## Changes over time", "## Contested findings (share)\n- 10% vs 13%\n\n## Changes over time")
    result = b.check_report(bad)
    assert not result["conflict_kept_with_both_values"]


def test_check_report_requires_numeric_values_in_tables():
    prose = GOOD_REPORT.split("## Contested findings")[0] + """## Contested findings
- 2024 sales: -21% [European Heat Pump Association, 2025-05-12] vs -17% [EnergyWatch, 2025-06-03].

## Changes over time
- Share rose from 10% [International Energy Agency, 2023-11-20] to 13% [International Energy Agency, 2026-03-15].

## Coverage gaps
- Policy incentives: search timed out [GSE (Italy), 2025-02-10].
"""
    result = b.check_report(prose)
    assert result["conflict_kept_with_both_values"] and not result["numeric_values_in_tables"]


def test_check_report_requires_the_coverage_gap():
    assert not b.check_report(GOOD_REPORT.replace("Policy incentives", "Nothing"))["coverage_gap_for_incentives"]


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
