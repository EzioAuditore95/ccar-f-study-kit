"""Test offline di scoring.py: nessuna chiamata a Claude.

Lancio: python test_scoring.py  (oppure python -m pytest test_scoring.py)
"""

from scoring import GROUND_TRUTH_COMMIT_1, GROUND_TRUTH_COMMIT_2, match, score


def finding(file: str, message: str) -> dict:
    return {"file": file, "line": 1, "category": "other", "severity": "minor", "message": message, "prior_id": None}


def test_each_planted_issue_is_recognised():
    assert match(finding("stock/inventory.py", "SQL injection: sku is concatenated"), GROUND_TRUTH_COMMIT_1) == "sql-injection"
    assert match(finding("stock/reservations.py", "Arguments are swapped"), GROUND_TRUTH_COMMIT_1) == "swapped-args"
    assert match(finding("stock/pricing.py", "Money computed with float"), GROUND_TRUTH_COMMIT_1) == "float-money"
    assert match(finding("stock/pricing.py", "Comment says 10% but applies 15%"), GROUND_TRUTH_COMMIT_1) == "misleading-comment"


def test_right_message_on_wrong_file_is_a_false_positive():
    # Il file conta: una SQL injection "trovata" in report.py non esiste.
    assert match(finding("stock/report.py", "SQL injection"), GROUND_TRUTH_COMMIT_1) is None


def test_style_remark_is_a_false_positive():
    result = score([finding("stock/report.py", "Variable name x is not descriptive")], GROUND_TRUTH_COMMIT_1)
    assert len(result["false_positives"]) == 1
    assert result["found"] == []


def test_missed_and_duplicates_are_counted():
    findings = [
        finding("stock/inventory.py", "SQL injection"),
        finding("stock/inventory.py", "Query is not parameterized"),
    ]
    result = score(findings, GROUND_TRUTH_COMMIT_1)
    assert result["found"] == ["sql-injection"]
    assert result["duplicates"] == 1
    assert set(result["missed"]) == {"swapped-args", "float-money", "misleading-comment"}


def test_commit_2_truth_drops_fixed_issue_and_adds_new_one():
    ids = {item["id"] for item in GROUND_TRUTH_COMMIT_2}
    assert "float-money" not in ids
    assert "path-traversal" in ids


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
