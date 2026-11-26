"""Phase 2A: Parcel Prioritization using Merge Sort."""

from typing import List, Tuple

from .models import Parcel


def _sort_key(parcel: Parcel) -> Tuple[int, int, int, str]:
    """Return comparison tuple for prioritizing parcels.

    Order of precedence:
    1. Higher priority first (-parcel.priority)
    2. Earlier deadline first (parcel.deadline)
    3. Lighter weight first (parcel.weight) for tie-breaking
    4. Lexicographical parcel_id for full determinism
    """
    return (-parcel.priority, parcel.deadline, parcel.weight, parcel.parcel_id)


def _merge(left: List[Parcel], right: List[Parcel]) -> List[Parcel]:
    """Merge two sorted lists of Parcel objects while preserving stability."""
    merged: List[Parcel] = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        # Using <= keeps Merge Sort stable when keys are equal.
        if _sort_key(left[i]) <= _sort_key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # Append any remaining elements from either half.
    if i < len(left):
        merged.extend(left[i:])
    if j < len(right):
        merged.extend(right[j:])

    return merged


def merge_sort_parcels(parcels: List[Parcel]) -> List[Parcel]:
    """Sort parcels using recursive Merge Sort in O(N log N) time.

    Args:
        parcels: Unsorted list of Parcel objects.

    Returns:
        A new list of Parcel objects ordered by priority (desc) and deadline (asc).
    """
    if len(parcels) <= 1:
        return list(parcels)

    mid = len(parcels) // 2
    left_sorted = merge_sort_parcels(parcels[:mid])
    right_sorted = merge_sort_parcels(parcels[mid:])
    return _merge(left_sorted, right_sorted)
