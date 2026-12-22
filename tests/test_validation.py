import pytest

from creditapp.validation import ValidationError, parse_customer


def test_valid_record(customer):
    clean = parse_customer(customer)
    assert clean["LIMIT_BAL"] == 50000 and clean["PAY_1"] == 0


def test_strings_with_commas_and_spaces_are_accepted(customer):
    customer.update(LIMIT_BAL=" 50,000 ", BILL_AMT1="-1,200")
    clean = parse_customer(customer)
    assert clean["LIMIT_BAL"] == 50000 and clean["BILL_AMT1"] == -1200


def test_pay_0_is_an_alias_for_pay_1(customer):
    customer["PAY_0"] = customer.pop("PAY_1")
    assert parse_customer(customer)["PAY_1"] == 0


@pytest.mark.parametrize("field,value", [
    ("LIMIT_BAL", ""), ("LIMIT_BAL", "abc"), ("LIMIT_BAL", 0), ("LIMIT_BAL", -5), ("LIMIT_BAL", 10_000_001),
    ("PAY_1", 1.5), ("PAY_1", 9), ("PAY_1", -3), ("PAY_1", True),
    ("BILL_AMT1", "nan"), ("BILL_AMT1", "inf"), ("BILL_AMT1", "1e400"),
    ("PAY_AMT1", -1), ("PAY_AMT1", "1" * 25), ("PAY_AMT1", None), ("PAY_AMT1", [1]),
])
def test_bad_values_are_rejected(customer, field, value):
    customer[field] = value
    with pytest.raises(ValidationError) as e:
        parse_customer(customer)
    assert field in e.value.errors


def test_missing_field_is_named(customer):
    del customer["PAY_AMT6"]
    with pytest.raises(ValidationError) as e:
        parse_customer(customer)
    assert e.value.errors == {"PAY_AMT6": "Amount paid, month 6 (oldest) is required."}


def test_every_problem_is_reported_at_once():
    with pytest.raises(ValidationError) as e:
        parse_customer({})
    assert len(e.value.errors) == 19
