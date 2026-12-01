"""Evaluate structured-output fixtures without an LLM or third-party dependencies."""
from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Contract:
    required: Mapping[str, type]
    allow_extra: bool = False

@dataclass(frozen=True)
class Result:
    parseable: bool
    conforms: bool
    abstained: bool
    errors: tuple[str, ...]

@dataclass(frozen=True)
class Summary:
    total: int
    parse_rate: float
    contract_rate: float
    abstention_rate: float
    results: tuple[Result, ...]


def evaluate_one(raw: str, contract: Contract) -> Result:
    try:
        value = json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return Result(False, False, False, ("invalid_json",))
    if not isinstance(value, dict):
        return Result(True, False, False, ("root_must_be_object",))
    if value.get("abstain") is True:
        return Result(True, False, True, ())
    errors: list[str] = []
    for name, expected in contract.required.items():
        if name not in value: errors.append(f"missing:{name}")
        elif not isinstance(value[name], expected) or (expected is int and isinstance(value[name], bool)):
            errors.append(f"type:{name}")
    if not contract.allow_extra:
        extras = sorted(set(value) - set(contract.required))
        if extras: errors.extend(f"extra:{name}" for name in extras)
    return Result(True, not errors, False, tuple(errors))


def evaluate(raw_outputs: Sequence[str], contract: Contract) -> Summary:
    results = tuple(evaluate_one(raw, contract) for raw in raw_outputs)
    n = len(results)
    if n == 0: return Summary(0, 0.0, 0.0, 0.0, results)
    return Summary(n, sum(r.parseable for r in results) / n,
                   sum(r.conforms for r in results) / n,
                   sum(r.abstained for r in results) / n, results)
