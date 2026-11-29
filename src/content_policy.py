"""Local-first content screening over an already cached transcript.

This module is deliberately separate from advertisement detection. It never downloads audio,
calls an LLM, or mutates the ad marker tables. A caller may turn an approved flag into a
source-time ``mute`` edit after human review.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
import re
from typing import Iterable, Mapping, Any


@dataclass(frozen=True)
class ContentRule:
    id: str
    category: str
    pattern: str
    severity: str = "review"
    action: str = "flag"
    is_regex: bool = False
    enabled: bool = True

    def compiled(self) -> re.Pattern[str]:
        expression = self.pattern if self.is_regex else re.escape(self.pattern)
        return re.compile(expression, re.IGNORECASE)


@dataclass(frozen=True)
class ContentFlag:
    rule_id: str
    category: str
    severity: str
    action: str
    start: float
    end: float
    text: str
    matched_text: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _word_bounds(segment: Mapping[str, Any]) -> list[tuple[str, float, float]]:
    words = segment.get("words") or []
    result = []
    for word in words:
        if not isinstance(word, Mapping):
            continue
        text = str(word.get("word") or word.get("text") or "").strip()
        start, end = word.get("start"), word.get("end")
        if text and start is not None and end is not None and float(end) >= float(start):
            result.append((text, float(start), float(end)))
    return result


def _match_times(segment: Mapping[str, Any], match: re.Match[str]) -> tuple[float, float]:
    words = _word_bounds(segment)
    if words:
        cursor = 0
        first = last = None
        for word, start, end in words:
            offset = str(segment.get("text") or "").lower().find(word.lower(), cursor)
            if offset < 0:
                continue
            word_end = offset + len(word)
            cursor = word_end
            if word_end > match.start() and offset < match.end():
                first = start if first is None else first
                last = end
        if first is not None and last is not None:
            return first, last

    start = float(segment.get("start", 0.0))
    end = float(segment.get("end", start))
    text_len = max(1, len(str(segment.get("text") or "")))
    return start + (end - start) * match.start() / text_len, start + (end - start) * match.end() / text_len


def screen_transcript(transcript: Iterable[Mapping[str, Any]], rules: Iterable[ContentRule]) -> list[ContentFlag]:
    """Return deterministic, timestamped flags from cached transcript segments."""
    active = [(rule, rule.compiled()) for rule in rules if rule.enabled]
    flags: list[ContentFlag] = []
    for segment in transcript:
        text = str(segment.get("text") or "")
        if not text:
            continue
        for rule, expression in active:
            for match in expression.finditer(text):
                start, end = _match_times(segment, match)
                if end <= start:
                    continue
                flags.append(ContentFlag(
                    rule_id=rule.id, category=rule.category, severity=rule.severity,
                    action=rule.action, start=start, end=end, text=text,
                    matched_text=match.group(0),
                ))
    return sorted(flags, key=lambda flag: (flag.start, flag.end, flag.rule_id))


def approved_mute_edits(flags: Iterable[ContentFlag], approved_rule_ids: set[str]) -> list[dict[str, Any]]:
    """Convert explicitly approved mute flags to renderer edit dictionaries."""
    return [
        {"start": flag.start, "end": flag.end, "mute": True,
         "policy_rule_id": flag.rule_id, "category": flag.category}
        for flag in flags
        if flag.rule_id in approved_rule_ids and flag.action == "mute"
    ]
