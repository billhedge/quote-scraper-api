class AppError(Exception):  # Base exception
    """Base for every expected failure. main() catches this and returns 1."""


class FetchError(AppError):
    """the browser could not load the page or the quotes never appeared"""


class ParseError(AppError):
    """the HTML isn't shaped the way we expect"""


class StorageError(AppError):
    """the database is causing a problem (read/write)"""
