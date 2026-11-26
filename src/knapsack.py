"""Phase 2B: Optimized Box/Vehicle Packing using 0/1 Knapsack Dynamic Programming."""

from typing import List

from .models import PackingPlan, Parcel


def knapsack_packing_plan(
    sorted_parcels: List[Parcel],
    capacity: int,
    keep_dp_table: bool = True,
) -> PackingPlan:
    """Compute the optimal parcel subset using bottom-up 0/1 Knapsack DP.

    Args:
        sorted_parcels: Parcels already ordered by Merge Sort.
        capacity: Maximum integer weight capacity of the delivery vehicle/box.
        keep_dp_table: Whether to retain the full (N+1) x (W+1) DP table for evidence.
            For large benchmark runs, callers can pass False to reduce memory overhead.

    Returns:
        PackingPlan containing selected parcels, total weight, total value, and DP table.
    """
    if capacity < 0:
        raise ValueError("Vehicle capacity must be non-negative.")

    n = len(sorted_parcels)

    if keep_dp_table:
        # dp[i][w] = maximum value achievable using the first i parcels within weight w
        dp: List[List[int]] = [[0] * (capacity + 1) for _ in range(n + 1)]

        for i in range(1, n + 1):
            parcel = sorted_parcels[i - 1]
            p_weight = parcel.weight
            p_value = parcel.value
            prev_row = dp[i - 1]
            curr_row = dp[i]

            for w in range(capacity + 1):
                if p_weight <= w:
                    take_value = p_value + prev_row[w - p_weight]
                    skip_value = prev_row[w]
                    curr_row[w] = take_value if take_value > skip_value else skip_value
                else:
                    curr_row[w] = prev_row[w]

        # Backtrack through the DP table to recover the exact selected parcels.
        selected: List[Parcel] = []
        w_rem = capacity
        for i in range(n, 0, -1):
            if dp[i][w_rem] != dp[i - 1][w_rem]:
                parcel = sorted_parcels[i - 1]
                selected.append(parcel)
                w_rem -= parcel.weight

        selected.reverse()
        total_value = dp[n][capacity]
        total_weight = sum(p.weight for p in selected)

        return PackingPlan(
            capacity=capacity,
            sorted_parcels=sorted_parcels,
            selected_parcels=selected,
            total_weight=total_weight,
            total_value=total_value,
            dp_table=dp,
        )

    # Space-optimized variant (only used if caller explicitly sets keep_dp_table=False)
    # Still tracks choice bits per item so exact parcel reconstruction remains possible.
    dp_row = [0] * (capacity + 1)
    chosen = [[False] * (capacity + 1) for _ in range(n)]

    for i, parcel in enumerate(sorted_parcels):
        p_weight = parcel.weight
        p_value = parcel.value
        for w in range(capacity, p_weight - 1, -1):
            candidate = dp_row[w - p_weight] + p_value
            if candidate > dp_row[w]:
                dp_row[w] = candidate
                chosen[i][w] = True

    selected = []
    w_rem = capacity
    for i in range(n - 1, -1, -1):
        if chosen[i][w_rem]:
            parcel = sorted_parcels[i]
            selected.append(parcel)
            w_rem -= parcel.weight
    selected.reverse()

    return PackingPlan(
        capacity=capacity,
        sorted_parcels=sorted_parcels,
        selected_parcels=selected,
        total_weight=sum(p.weight for p in selected),
        total_value=dp_row[capacity],
        dp_table=[],
    )


def format_dp_table(dp_table: List[List[int]], parcels: List[Parcel], max_cols: int = 21) -> str:
    """Format the 0/1 Knapsack DP table into a readable ASCII table for reports."""
    if not dp_table:
        return "(DP table omitted)"

    num_cols = len(dp_table[0])
    step = 1
    if num_cols > max_cols:
        # Sample evenly if capacity is very large so the table stays readable.
        step = max(1, (num_cols - 1) // (max_cols - 1))

    col_indices = list(range(0, num_cols, step))
    if col_indices[-1] != num_cols - 1:
        col_indices.append(num_cols - 1)

    header = "Item \\ Cap | " + " ".join(f"{w:>3}" for w in col_indices)
    separator = "-" * len(header)
    lines = [header, separator]

    for i, row in enumerate(dp_table):
        label = "0 (none)" if i == 0 else f"{i} ({parcels[i - 1].parcel_id})"
        values_str = " ".join(f"{row[w]:>3}" for w in col_indices)
        lines.append(f"{label:<10} | {values_str}")

    return "\n".join(lines)
