"""Shared configuration helpers for environment-specific settings."""

import os


def env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name, default)
    return value.strip() if value is not None else None
