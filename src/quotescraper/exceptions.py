class AppError(Exception):  # Base exception
    """Base for every expected failure. main() catches this and returns 1."""


class FetchError(AppError):
    """timeout, connection, non-2xx, HTML not UTF-8"""


class ParseError(AppError):
    """the HTML isn't shaped the way we expect"""
