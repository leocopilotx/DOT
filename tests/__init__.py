"""Test package for API, chatbot, and semantic search modules."""

from __future__ import annotations

import os


# Keep test data isolated from manual evaluator data.
# Pytest fixtures clear tables between tests, so tests must never run on app.db.
os.environ.setdefault("DATABASE_URL", "sqlite:///./tests/test_app.db")
