"""Multicore utilities for Metaflow"""

from concurrent.futures import ThreadPoolExecutor


def parallel_map(func, items):
    """Apply function to items in parallel and return results in order."""
    items = list(items)
    if not items:
        return []

    # Use ThreadPoolExecutor for parallel execution
    with ThreadPoolExecutor() as executor:
        results = list(executor.map(func, items))
    return results
