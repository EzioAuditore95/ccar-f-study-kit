"""Suite scritta PRIMA dell'implementazione: comportamento atteso, casi
limite, input non validi. Lancio: python test_durations.py

Il formato dell'output (una riga per test fallito, con atteso e ottenuto)
è pensato per essere incollato a Claude così com'è.
"""

import traceback

from durations import to_ms

CASES = [
    # comportamento atteso
    ("plain number under 100 is seconds", "1.5", 1500),
    ("plain number from 100 is milliseconds", "1500", 1500),
    ("seconds suffix", "90s", 90_000),
    ("minutes suffix", "2m", 120_000),
    ("milliseconds suffix", "250ms", 250),
    # casi limite
    ("empty string is null", "", None),
    ("None is null", None, None),
    ("whitespace around the value", "  45s ", 45_000),
    ("uppercase unit", "3M", 180_000),
    ("fractional milliseconds are rounded half up", "0.0015", 2),
]
INVALID = [
    ("negative duration", "-5s"),
    ("unknown unit", "5h"),
    ("not a number", "abc"),
]


def run() -> list[str]:
    failures = []
    for name, value, expected in CASES:
        try:
            got = to_ms(value)
        except Exception as exc:  # noqa: BLE001
            failures.append(f"FAIL {name}: to_ms({value!r}) raised {type(exc).__name__}: {exc}; expected {expected!r}")
            continue
        if got != expected or type(got) is not type(expected):
            failures.append(f"FAIL {name}: to_ms({value!r}) returned {got!r}; expected {expected!r}")
    for name, value in INVALID:
        try:
            got = to_ms(value)
        except ValueError:
            continue
        except Exception as exc:  # noqa: BLE001
            failures.append(f"FAIL {name}: to_ms({value!r}) raised {type(exc).__name__}; expected ValueError")
            continue
        failures.append(f"FAIL {name}: to_ms({value!r}) returned {got!r}; expected ValueError")
    return failures


if __name__ == "__main__":
    try:
        failures = run()
    except Exception:  # noqa: BLE001
        failures = ["ERROR importing or running the tests:\n" + traceback.format_exc(limit=2)]
    total = len(CASES) + len(INVALID)
    print("\n".join(failures))
    print(f"{total - len(failures)}/{total} passed")
