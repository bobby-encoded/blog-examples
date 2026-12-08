# Plan 001: Can this item be returned?

The spec says what and why. This file says how.

## Stack

Python 3.12, standard library only (principle 4). Tests use `unittest`.

## Layout

```
src/returns_policy.py        the whole feature
tests/test_returns_policy.py one test class, test names start with the rule ID
```

## Interface

```python
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Item:
    price_cents: int
    shipping_cents: int = 0
    delivered_on: date | None = None
    final_sale: bool = False

@dataclass(frozen=True)
class Decision:
    accepted: bool
    refund_cents: int
    message: str

def decide_return(item: Item, today: date, reason: str) -> Decision: ...
```

- Bad input (rule R0) raises `ValueError`.
- `today` is an argument (principle 2). Nothing imports the clock.
- All amounts are `int` cents (principle 1). The restocking fee is computed with integer arithmetic.

## Shape of the code

One public function that reads top to bottom in the order the spec gives: check the input, then the three
refusals in the order R1, R5, R4, then the refund. Small helpers for the window length and the fee.

## How to run the tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
