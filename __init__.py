"""
Qwen Code Checker Package

A standalone code review system using Qwen2.5-0.5B to review code against UCCP.
"""

from .qwen_code_checker import (
    QwenCodeChecker,
    get_code_checker,
    check_response_for_code
)

__version__ = '1.0.0'
__all__ = [
    'QwenCodeChecker',
    'get_code_checker',
    'check_response_for_code'
]

