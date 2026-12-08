import pytest
from decimal import Decimal
from src.component import calculate_valuation, valuate_fleet


# Normal case: 2015 car with over 50k miles should just get the 10% mileage penalty
def test_normal_valuation():
    actual = calculate_valuation(Decimal("10000"), 60000, 2015)
    assert actual == Decimal("9000.00")


# Boundary test: 2009 is before 2010 so it gets the 50% age penalty
def test_boundary_year_2009_gets_penalty():
    actual = calculate_valuation(Decimal("10000"), 30000, 2009)
    assert actual == Decimal("5000.00")


# Boundary test: 2010 is right on the cutoff, so no age penalty should happen
def test_boundary_year_2010_no_penalty():
    actual = calculate_valuation(Decimal("10000"), 20000, 2010)
    assert actual == Decimal("10000.00")


# Boundary test: 50,000 miles isn't over 50,000 so no mileage penalty
def test_boundary_mileage_50000_no_penalty():
    actual = calculate_valuation(Decimal("10000"), 50000, 2015)
    assert actual == Decimal("10000.00")


# Boundary test: 50,001 miles is just over the limit so the 10% penalty is applied
def test_boundary_mileage_50001_gets_penalty():
    actual = calculate_valuation(Decimal("10000"), 50001, 2015)
    assert actual == Decimal("9000.00")


# Edge case: 0 miles on a newer car should keep the full £10,000 value
def test_edge_zero_mileage():
    actual = calculate_valuation(Decimal("10000"), 0, 2022)
    assert actual == Decimal("10000.00")

# Invalid input: negative mileage should raise ValueError
def test_invalid_negative_mileage():
    with pytest.raises(ValueError, match="Invalid mileage"):
        calculate_valuation(Decimal("10000"), -1, 2020)


# Edge case: £0 base price should stay £0.00
def test_edge_zero_base_price():
    actual = calculate_valuation(Decimal("0"), 25000, 2020)
    assert actual == Decimal("0.00")

# Invalid input: negative base price should raise ValueError
def test_invalid_negative_base_price():
    with pytest.raises(ValueError, match="Invalid base price"):
        calculate_valuation(Decimal("-100"), 20000, 2020)



# Fleet integration: checks valuate_fleet adds up normal and 10%-reduced cars properly
def test_integration_fleet_valuation():
    fleet = [
        # Normal vechicle worth £10000
        {"base_price": Decimal("10000"), "mileage": 20000, "year": 2020},
        # High-mileage vechicle with 10% penalty worth £9000
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2015},
    ]
    # Total valuation £10000 + £9000 = £19000
    assert valuate_fleet(fleet) == Decimal("19000.00")


# Fleet integration: checks a car with both penalties alongside a newer car
def test_integration_fleet_combined_penalty():
    fleet = [
        # Old high-mileage car with both penalties (50% off -> £5000, then 10% off -> £4500)
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2008},
        # Newer low-mileage car worth £10000
        {"base_price": Decimal("10000"), "mileage": 10000, "year": 2021},
    ]
    # Total valuation £4500 + £10000 = £14500
    assert valuate_fleet(fleet) == Decimal("14500.00")


# Edge case: empty list should return 0.00
def test_edge_empty_fleet():
    assert valuate_fleet([]) == Decimal("0.00")


# Regression test: old car (2008) with high mileage (60k) needs both reductions in order
def test_regression_old_high_mileage_vehicle():
    actual = calculate_valuation(Decimal("10000"), 60000, 2008)
    # (10000 - 50% -> 5000 - 10% -> 4500)
    assert actual == Decimal("4500.00")