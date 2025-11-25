"""
Input Validation Utilities
Handles validation of user inputs, URLs, and content
"""

import re
from typing import Tuple
from urllib.parse import urlparse


def validate_input(user_idea: str) -> Tuple[bool, str]:
    """
    Validate user input

    Args:
        user_idea: User's product idea description

    Returns:
        Tuple[bool, str]: (is_valid, error_message)
    """
    if not user_idea or not user_idea.strip():
        return False, "❌ Please enter your product idea!"

    if len(user_idea.strip()) < 10:
        return False, "❌ Product idea description is too short, please provide more details"

    return True, ""


def validate_url(url: str) -> bool:
    """
    Validate URL format

    Args:
        url: URL string to validate

    Returns:
        bool: True if URL is valid, False otherwise
    """
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False
