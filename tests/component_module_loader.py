"""Load integration modules that have no Home Assistant runtime dependency."""

from __future__ import annotations

from importlib import import_module
from pathlib import Path
from types import ModuleType
import sys

COMPONENT_PATH = (
    Path(__file__).resolve().parents[1]
    / "custom_components"
    / "transportnsw_departures"
)
PACKAGE_NAME = "transportnsw_departures_test_package"

if PACKAGE_NAME not in sys.modules:
    package = ModuleType(PACKAGE_NAME)
    package.__path__ = [str(COMPONENT_PATH)]
    sys.modules[PACKAGE_NAME] = package


def load_component_module(module_name: str) -> ModuleType:
    """Import a pure integration module without running the HA package init."""
    return import_module(f"{PACKAGE_NAME}.{module_name}")
