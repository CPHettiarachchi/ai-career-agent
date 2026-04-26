"""
helpers.py — Utility functions
"""
import re, json
from datetime import datetime
from typing import List, Dict

def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())

def format_date(iso_str: str) -> str:
    try:
        return datetime.fromisoformat(iso_str).strftime("%b %d, %Y")
    except Exception:
        return iso_str[:10] if iso_str else "Unknown"

def safe_json_parse(text: str, default=None):
    try:
        clean = re.sub(r"```(?:json)?|```", "", text).strip()
        return json.loads(clean)
    except Exception:
        return default if default is not None else {}

def score_to_label(score: int) -> str:
    if score >= 80: return "Excellent Match"
    if score >= 65: return "Good Match"
    if score >= 50: return "Moderate Match"
    if score >= 35: return "Weak Match"
    return "Poor Match"

def score_to_color(score: int) -> str:
    if score >= 70: return "#34d399"
    if score >= 50: return "#fbbf24"
    return "#f87171"
