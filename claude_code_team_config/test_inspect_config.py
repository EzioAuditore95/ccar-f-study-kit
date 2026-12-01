"""Test offline di inspect_config.py: nessuna chiamata a Claude.

Ogni test fissa una delle regole di caricamento che la guida d'esame chiede
di conoscere (Domain 3). Lancio: python -m pytest test_inspect_config.py
oppure semplicemente python test_inspect_config.py.
"""

from inspect_config import glob_to_regex, mcp_servers, on_demand_workflows, sources_for


def markers(target: str) -> set[str]:
    return {m for src in sources_for(target) for m in src.markers}


def test_project_claude_md_and_unscoped_rule_always_load():
    # CONCETTO 1 e 3: il CLAUDE.md di progetto e una regola senza `paths`
    # arrivano in ogni caso, anche per un file fuori dai package.
    assert {"STD-PROJECT", "RULE-SECURITY"} <= markers("infra/main.tf")


def test_directory_claude_md_only_under_its_directory():
    # CONCETTO 1: il CLAUDE.md di payments non arriva a chi lavora sul catalogo.
    assert "STD-PAYMENTS" in markers("packages/payments/api/refunds.py")
    assert "STD-PAYMENTS" not in markers("packages/catalog/api/products.py")


def test_imports_are_selective_per_package():
    # CONCETTO 2: ogni package importa solo gli standard che gli servono.
    assert {"STD-PCI", "STD-MONEY"} <= markers("packages/payments/api/refunds.py")
    assert "STD-PCI" not in markers("packages/catalog/api/products.py")
    assert "STD-API-ERRORS" in markers("packages/catalog/api/products.py")


def test_path_rule_matches_tests_in_every_package():
    # CONCETTO 3: il glob trova i test ovunque, senza un CLAUDE.md per cartella.
    assert "RULE-TESTING" in markers("packages/payments/tests/test_refunds.py")
    assert "RULE-TESTING" in markers("packages/catalog/tests/test_products.py")
    assert "RULE-TESTING" not in markers("packages/catalog/api/products.py")


def test_terraform_rule_stays_out_of_python_code():
    assert "RULE-TERRAFORM" in markers("infra/main.tf")
    assert "RULE-TERRAFORM" not in markers("packages/payments/api/refunds.py")


def test_glob_semantics():
    assert glob_to_regex("**/test_*.py").match("a/b/c/test_x.py")
    assert glob_to_regex("**/test_*.py").match("test_x.py")
    assert not glob_to_regex("packages/*/api/**/*.py").match("packages/payments/tests/test_refunds.py")


def test_forked_skill_is_isolated_and_restricted():
    # CONCETTO 5: la skill verbosa gira in fork e può solo leggere.
    skills = {item["invoke"]: item for item in on_demand_workflows()}
    assert skills["/analyze-deps"]["context"] == "fork"
    assert "Bash" not in skills["/analyze-deps"]["allowed-tools"]
    assert skills["/scaffold-migration"]["allowed-tools"] == "Write"


def test_mcp_secrets_come_from_environment():
    # CONCETTO 7: ogni server dichiara le variabili che gli servono; nessun
    # token è scritto in chiaro nel file.
    servers = {srv["server"]: srv for srv in mcp_servers()}
    assert "TICKETS_API_TOKEN" in servers["tickets"]["env_vars"]
    assert "GITHUB_TOKEN" in servers["github"]["env_vars"]


if __name__ == "__main__":
    tests = [obj for name, obj in dict(globals()).items() if name.startswith("test_")]
    for test in tests:
        test()
    print(f"{len(tests)} test superati")
