"""Pytest root marker.

Reason: with the default ``prepend`` import mode pytest inserts the
rootdir on ``sys.path`` when a conftest lives here, which is what makes
``import logic...`` work from ``src/tests``. The file is intentionally
empty otherwise.
"""
