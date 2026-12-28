"""Chinese AI Cliché & Sentence-Length ECG Detector (by Gaibi / 改笔)."""

from .analyzer import (
    AnalyzeResult,
    analyze_text,
    format_html_report,
    format_markdown_report,
    highlight_html,
)
from .rules import ClicheRule, RULES, get_rules_for_scene

__all__ = [
    "AnalyzeResult",
    "ClicheRule",
    "RULES",
    "analyze_text",
    "format_html_report",
    "format_markdown_report",
    "get_rules_for_scene",
    "highlight_html",
]
__version__ = "1.0.0"
