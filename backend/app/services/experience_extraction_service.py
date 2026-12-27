"""Heuristic extraction of total years of experience from resume text."""

from datetime import datetime
import re
from typing import Optional

_YEAR_PHRASE = re.compile(r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:professional\s+|work\s+|industry\s+|relevant\s+)?experience", re.I)
_DATE_RANGE = re.compile(r"\b(20\d{2}|19\d{2})\s*(?:-|–|—|to)\s*(20\d{2}|19\d{2}|present|current|now)\b", re.I)


def extract_years_experience(text: str) -> Optional[float]:
    if not text:
        return None
    explicit = [float(m) for m in _YEAR_PHRASE.findall(text)]
    if explicit:
        return round(min(max(explicit), 45.0), 1)

    now_y = datetime.now().year
    ranges = sorted(
        (int(s), now_y if e.lower() in {"present", "current", "now"} else int(e))
        for s, e in _DATE_RANGE.findall(text)
    )
    ranges = [(s, e) for s, e in ranges if 1975 <= s <= e <= now_y + 1 and e - s <= 45]
    if not ranges:
        return None

    merged = [list(ranges[0])]
    for s, e in ranges[1:]:
        if s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return round(min(float(sum(max(1, e - s) if e == s else e - s for s, e in merged)), 45.0), 1)
