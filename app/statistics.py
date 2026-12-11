"""Calculate summary statistics from a user's calculation history."""

from collections import Counter
from statistics import mean


def calculate_statistics(calculations):
    """Return summary statistics for a collection of calculations."""

    total = len(calculations)

    breakdown = {
        "Add": 0,
        "Sub": 0,
        "Multiply": 0,
        "Divide": 0,
    }

    # Handle an empty calculation history.
    if total == 0:
        return {
            "total_calculations": 0,
            "average_a": None,
            "average_b": None,
            "average_result": None,
            "most_used_operation": None,
            "operation_breakdown": breakdown,
        }

    # Count the frequency of each operation.
    counts = Counter(c.type for c in calculations)
    breakdown.update(counts)

    # Identify the most frequently used operation.
    most_used = counts.most_common(1)[0][0]

    return {
        "total_calculations": total,
        "average_a": round(mean(c.a for c in calculations), 2),
        "average_b": round(mean(c.b for c in calculations), 2),
        "average_result": round(mean(c.result for c in calculations), 2),
        "most_used_operation": most_used,
        "operation_breakdown": breakdown,
    }
