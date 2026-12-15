import pytest
from decimal import Decimal
from src.component import calculate_valuation, valuate_fleet

# Normal Test Cases

# Normal: 2020 car with 20k miles so should have no reduction
def test_normal_no_penalty():
    actual = calculate_valuation(Decimal("10000"), 20000, 2020)
    assert actual == Decimal("10000.00")


# Normal: Mordern low-mileage car with lower base price should have no penalty
def test_normal_low_price_no_penalty():
    actual = calculate_valuation(Decimal("5000.00"), 15000, 2021)
    assert actual == Decimal("5000.00")


# Normal: 2011 car with 10k miles so should have no penalty
def test_normal_2011_no_penalty():
    actual = calculate_valuation(Decimal("8000"), 10000, 2011)
    assert actual == Decimal("8000.00")


# Normal: 2008 car with 20k miles so should have 50% age penalty
def test_normal_age_penalty():
    actual = calculate_valuation(Decimal("4000"), 20000, 2008)
    assert actual == Decimal("2000.00")


# Normal: 2015 car with 60k miles should just get the 10% mileage penalty
def test_normal_high_mileage_penalty():
    actual = calculate_valuation(Decimal("10000"), 60000, 2015)
    assert actual == Decimal("9000.00")


# Boundary Test Cases


# Boundary test: 2009 is before 2010 so it gets the 50% age penalty
def test_boundary_year_2009_gets_penalty():
    actual = calculate_valuation(Decimal("10000"), 30000, 2009)
    assert actual == Decimal("5000.00")


# Boundary test: 2010 is the cutoff, so no age penalty should happen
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


# Boundary test: 2009 car with 60k miles so should get both 50% age and 10% mileage penalties
def test_boundary_both_penalties():
    actual = calculate_valuation(Decimal("10000"), 60000, 2009)
    # (10000 - 50% = 5000 - 10% = 4500)
    assert actual == Decimal("4500.00")


# Boundary test: 2010 car with 60k miles so gets 10% mileage penalty
def test_boundary_2010_mileage_penalty():
    actual = calculate_valuation(Decimal("10000"), 60000, 2010)
    assert actual == Decimal("9000.00")


# Boundary test: 2009 car with 50k miles gets 50% age penalty
def test_boundary_2009_age_penalty():
    actual = calculate_valuation(Decimal("10000"), 50000, 2009)
    assert actual == Decimal("5000.00")


# Boundary test: 2010 car with 50,001 miles gets 10% penalty
def test_boundary_2010_mileage_penalty_50001():
    actual = calculate_valuation(Decimal("10000"), 50001, 2010)
    assert actual == Decimal("9000.00")


# Edge Test Cases


# Edge case: 0 miles on a newer car should keep the full £10,000 value
def test_edge_zero_mileage():
    actual = calculate_valuation(Decimal("10000"), 0, 2022)
    assert actual == Decimal("10000.00")


# Edge case: £0 base price should stay £0.00
def test_edge_zero_base_price():
    actual = calculate_valuation(Decimal("0"), 25000, 2020)
    assert actual == Decimal("0.00")


# Edge case: Zero base price with both penalties should return £0.00
def test_edge_zero_base_price_with_penalties():
    actual = calculate_valuation(Decimal("0"), 60000, 2008)
    assert actual == Decimal("0.00")

# Rounding Test Cases

# Rounding: £999.99 base price with 10% penalty should round to £899.99
def test_rounding_mileage_penalty():
    actual = calculate_valuation(Decimal("999.99"), 60000, 2020)
    assert actual == Decimal("899.99")


# Rounding: Base price of 100.01 with 50% age penalty should round down to £50.00
def test_rounding_age_penalty():
    actual = calculate_valuation(Decimal("100.01"), 20000, 2008)
    assert actual == Decimal("50.00")


# Precision Test Cases


# Precision case: 100.05 with 0 miles and 2022 year should preserve exact decimal places
def test_decimal_exact_value_preserved():
    actual = calculate_valuation(Decimal("100.05"), 0, 2022)
    assert actual == Decimal("100.05")


# Precision case: high-value valuation should preserve exact decimal places
def test_precision_high_value_car():
    actual = calculate_valuation(Decimal("45678.90"), 30000, 2018)
    assert actual == Decimal("45678.90")


# Invalid Input Test Cases


# Invalid input: negative base price should raise ValueError
def test_invalid_negative_base_price():
    with pytest.raises(ValueError, match="Invalid base price"):
        calculate_valuation(Decimal("-100"), 20000, 2020)


# Invalid input: negative mileage should raise ValueError
def test_invalid_negative_mileage():
    with pytest.raises(ValueError, match="Invalid mileage"):
        calculate_valuation(Decimal("10000"), -5000, 2020)


# Fleet Integration Test Cases


# Edge case: empty list should return 0.00
def test_edge_empty_fleet():
    assert valuate_fleet([]) == Decimal("0.00")


# Fleet integration: Checks single car so should return the same as calculate_valuation
def test_fleet_single_car_no_penalty():
    fleet = [
        {"base_price": Decimal("10000"), "mileage": 20000, "year": 2020}
    ]
    assert valuate_fleet(fleet) == Decimal("10000.00")


# Fleet integration: checks single car with 10% mileage penalty returns the same as calculate_valuation
def test_fleet_single_car_mileage_penalty():
    fleet = [
        {"base_price": Decimal("12000"), "mileage": 60000, "year": 2016}
    ]
    assert valuate_fleet(fleet) == Decimal("10800.00")


# Fleet integration: Checks single car with 50% age penalty returns the same as calculate_valuation
def test_fleet_single_car_age_penalty():
    fleet = [
        {"base_price": Decimal("8000"), "mileage": 30000, "year": 2008}
    ]
    assert valuate_fleet(fleet) == Decimal("4000.00")


# Fleet integration: checks valuate_fleet adds up normal and 10%-reduced cars properly
def test_fleet_valuation():
    fleet = [
        # Normal vechicle worth £10000
        {"base_price": Decimal("10000"), "mileage": 20000, "year": 2020},
        # High-mileage vechicle with 10% penalty worth £9000
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2015},
    ]
    # Total valuation £10000 + £9000 = £19000
    assert valuate_fleet(fleet) == Decimal("19000.00")


# Fleet integration: checks a car with both penalties alongside a newer car
def test_fleet_combined_penalty():
    fleet = [
        # Old high-mileage car with both penalties (50% off -> £5000, then 10% off -> £4500)
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2008},
        # Newer low-mileage car worth £10000
        {"base_price": Decimal("10000"), "mileage": 10000, "year": 2021},
    ]
    # Total valuation £4500 + £10000 = £14500
    assert valuate_fleet(fleet) == Decimal("14500.00")


# Fleet integration: three cars should total 23500.00
def test_fleet_mixed_vehicles_and_penalties():
    fleet = [
        # Normal Vechicle worth £10000
        {"base_price": Decimal("10000"), "mileage": 20000, "year": 2020},
        # High-mileage vechicle with 10% penalty worth £9000
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2015},
        # Old vechicle with 50% penalty worth £5000
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2008},
    ]
    # £10000 + £9000 + £5000 = £23500.00
    assert valuate_fleet(fleet) == Decimal("23500.00")


# Fleet integration: multiple older cars with mixed mileages
def test_fleet_multiple_older_vehicles():
    fleet = [
        # Older car with low mileage 50% penalty worth £3000
        {"base_price": Decimal("6000"), "mileage": 20000, "year": 2007},
        # Older car with high mileage with 50% and 10% penalties worth £3600
        {"base_price": Decimal("8000"), "mileage": 70000, "year": 2006},
    ]
    # £3000 + £3600 = £6600.00
    assert valuate_fleet(fleet) == Decimal("6600.00")


# Fleet integration: five cars across all rule branches should total 36500.00
def test_fleet_five_vehicles_all_branches():
    fleet = [
        # Normal vechicle worth £10000
        {"base_price": Decimal("10000"), "mileage": 15000, "year": 2020},
        # High-mileage vechicle with 10% penalty worth £9000
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2015},
        # Older vechicle with 50% penalty worth £5000
        {"base_price": Decimal("10000"), "mileage": 20000, "year": 2008},
        # Older high-mileage vechicle with both penalties worth £4500
        {"base_price": Decimal("10000"), "mileage": 60000, "year": 2008},
        # Normal vechicle worth £8000
        {"base_price": Decimal("8000"), "mileage": 50000, "year": 2010},
    ]
    # £10000 + £9000 + £5000 + £4500 + £8000 = £36500.00
    assert valuate_fleet(fleet) == Decimal("36500.00")


# Fleet invalid case: -500 base price in fleet should raise ValueError with "Invalid base price"
def test_fleet_propagates_invalid_input():
    fleet = [
        # Normal vechicle worth £10000
        {"base_price": Decimal("10000"), "mileage": 10000, "year": 2020},
        # Invalid vechicle with negative base price
        {"base_price": Decimal("-500"), "mileage": 10000, "year": 2020},
    ]
    # SHould raise VauleError
    with pytest.raises(ValueError, match="Invalid base price"):
        valuate_fleet(fleet)


# Regression test: old car (2008) with high mileage (60k) needs both reductions in order
def test_regression_old_high_mileage_vehicle():
    actual = calculate_valuation(Decimal("10000"), 60000, 2008)
    # (10000 - 50% -> 5000 - 10% -> 4500)
    assert actual == Decimal("4500.00")