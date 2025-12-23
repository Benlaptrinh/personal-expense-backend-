"""
Custom exceptions for Expense Management.
"""


class CategoryNotFoundException(Exception):
    """Raised when a category is not found."""

    pass


class CategoryHasExpensesException(Exception):
    """Raised when trying to delete a category that has associated expenses."""

    pass


class InvalidCSVFormatException(Exception):
    """Raised when CSV file format is invalid."""

    pass


class ExpenseNotFoundException(Exception):
    """Raised when an expense is not found."""

    pass


class InvalidDateException(Exception):
    """Raised when a date is invalid (e.g., in the future)."""

    pass


class InvalidAmountException(Exception):
    """Raised when an amount is invalid (e.g., <= 0)."""

    pass
