from typing import Callable, List, TypeVar

T = TypeVar("T")


def merge_sort(items: List[T], key: Callable[[T], tuple]) -> List[T]:
    """
    Stable Merge Sort: O(n log n) worst-case time, O(n) auxiliary space.
    Chosen as the primary sorter because stability preserves tie-breaking order.
    """
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    return _merge(left, right, key)


def _merge(left: List[T], right: List[T], key: Callable[[T], tuple]) -> List[T]:
    merged: List[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(items: List[T], key: Callable[[T], tuple]) -> List[T]:
    """
    Quick Sort (3-way partition): O(n log n) average time, O(n^2) worst-case.
    Included for runtime comparison against Merge Sort in benchmarks.
    """
    if len(items) <= 1:
        return list(items)

    pivot_val = key(items[len(items) // 2])
    less, equal, greater = [], [], []
    for item in items:
        k = key(item)
        if k < pivot_val:
            less.append(item)
        elif k > pivot_val:
            greater.append(item)
        else:
            equal.append(item)

    return quick_sort(less, key) + equal + quick_sort(greater, key)


def parcel_priority_key(parcel) -> tuple:
    """Sort by earliest deadline first, then highest priority, then ID."""
    return (parcel.deadline_min, -parcel.priority, parcel.parcel_id)
