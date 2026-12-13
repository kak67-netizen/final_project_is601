from types import SimpleNamespace

from app.statistics import calculate_statistics


def test_empty_statistics():
    result = calculate_statistics([])

    assert result["total_calculations"] == 0
    assert result["average_a"] is None
    assert result["average_b"] is None
    assert result["average_result"] is None
    assert result["most_used_operation"] is None
    assert result["operation_breakdown"] == {
        "Add": 0,
        "Sub": 0,
        "Multiply": 0,
        "Divide": 0,
    }


def test_statistics_with_multiple_calculations():
    calculations = [
        SimpleNamespace(a=10, b=5, type="Add", result=15),
        SimpleNamespace(a=8, b=2, type="Multiply", result=16),
        SimpleNamespace(a=6, b=4, type="Add", result=10),
    ]

    result = calculate_statistics(calculations)

    assert result["total_calculations"] == 3
    assert result["average_a"] == 8.0
    assert result["average_b"] == 3.67
    assert result["average_result"] == 13.67
    assert result["most_used_operation"] == "Add"
    assert result["operation_breakdown"] == {
        "Add": 2,
        "Sub": 0,
        "Multiply": 1,
        "Divide": 0,
    }


def test_statistics_with_negative_numbers():
    calculations = [
        SimpleNamespace(a=-10, b=5, type="Add", result=-5),
        SimpleNamespace(a=-4, b=2, type="Multiply", result=-8),
    ]

    result = calculate_statistics(calculations)

    assert result["total_calculations"] == 2
    assert result["average_a"] == -7.0
    assert result["average_b"] == 3.5
    assert result["average_result"] == -6.5


def test_most_used_operation_tie():
    calculations = [
        SimpleNamespace(a=10, b=2, type="Divide", result=5),
        SimpleNamespace(a=4, b=3, type="Add", result=7),
    ]

    result = calculate_statistics(calculations)

    assert result["most_used_operation"] == "Divide"
    assert result["operation_breakdown"]["Divide"] == 1
    assert result["operation_breakdown"]["Add"] == 1