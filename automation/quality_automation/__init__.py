"""Importable automation helpers for the training Pytest framework.

This package does not reimplement the story catalog API, the SQLite
repository, or the Quality Evidence Reporter. Those stay in their own labs.
"""

from .catalog_api import CatalogApi
from .config import AutomationConfig, ConfigError, load_config

__all__ = ["AutomationConfig", "CatalogApi", "ConfigError", "load_config"]
__version__ = "0.1.0"
