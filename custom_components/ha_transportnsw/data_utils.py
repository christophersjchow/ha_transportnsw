"""Pure helpers for reading journey data structures."""

from __future__ import annotations

from typing import Any


def get_journey_data(
    coordinator_data: dict[str, list[Any]] | None, subentry_id: str, journey_index: int
) -> Any | None:
    """Return one journey for a subentry when the coordinator has it."""
    if coordinator_data is None:
        return None

    journeys = coordinator_data.get(subentry_id)
    if journeys is None or not 0 <= journey_index < len(journeys):
        return None

    return journeys[journey_index]


def extract_from_hierarchy(
    obj: Any, path: str | None, separator: str = ".", default: Any = None
) -> Any:
    """Read a dot-separated path through nested dictionaries and lists."""
    if obj is None or path is None:
        return default

    for key in path.split(separator):
        if isinstance(obj, dict) and key in obj:
            obj = obj[key]
        elif isinstance(obj, list):
            try:
                obj = obj[int(key)]
            except (ValueError, IndexError):
                return default
        else:
            return default

    return obj
