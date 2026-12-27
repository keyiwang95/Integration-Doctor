"""Integration Doctor: diagnose broken Claude API integrations with the Claude Agent SDK."""

from .agent import RunTrace, build_options, diagnose
from .schema import CATEGORIES, DIAGNOSIS_SCHEMA

__all__ = ["CATEGORIES", "DIAGNOSIS_SCHEMA", "RunTrace", "build_options", "diagnose"]
__version__ = "0.1.0"
