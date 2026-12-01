from output_audit import Contract, evaluate, evaluate_one

CONTRACT = Contract({"label": str, "score": int})

def test_valid_output_conforms():
    result = evaluate_one('{"label":"ok","score":1}', CONTRACT)
    assert result.parseable and result.conforms

def test_invalid_json_is_not_parseable():
    assert not evaluate_one("not json", CONTRACT).parseable

def test_missing_and_wrong_type_are_diagnosed():
    result = evaluate_one('{"label":7,"score":"high"}', CONTRACT)
    assert result.errors == ("type:label", "type:score")

def test_boolean_does_not_pass_as_integer():
    assert "type:score" in evaluate_one('{"label":"ok","score":true}', CONTRACT).errors

def test_extra_fields_can_be_allowed_explicitly():
    contract = Contract({"label": str}, allow_extra=True)
    assert evaluate_one('{"label":"ok","trace":"x"}', contract).conforms

def test_abstentions_are_separate_from_contract_success():
    result = evaluate([ '{"abstain":true}', '{"label":"ok","score":1}', "bad" ], CONTRACT)
    assert result.abstention_rate == 1 / 3
    assert result.contract_rate == 1 / 3 and result.parse_rate == 2 / 3

def test_empty_batch_has_defined_zero_rates():
    result = evaluate([], CONTRACT)
    assert result.total == 0 and result.parse_rate == 0
