"""Чистые функции извлечения признаков из домена. 100% покрытие unit-тестами."""

from __future__ import annotations

import math
import re
from collections import Counter
from urllib.parse import urlparse

_HEX_LABEL_RE = re.compile(r"[0-9a-f]{8,}")
_VOWELS = frozenset("aeiou")
_KNOWN_WORDS = ("google", "yandex", "bank", "paypal", "login", "secure", "account", "mail")
_CONS = frozenset("bcdfghjklmnpqrstvwxz")


def shannon_entropy(s: str) -> float:
    if not s:
        return 0.0
    counts = Counter(s)
    n = len(s)
    return -sum((c / n) * math.log2(c / n) for c in counts.values())


def max_consonant_run(s: str) -> int:
    best = cur = 0
    for ch in s:
        if ch in _CONS:
            cur += 1
            best = max(best, cur)
        else:
            cur = 0
    return best


def _extract_label(domain: str) -> tuple[str, str]:
    raw = domain.strip().lower()
    host = urlparse(raw if "://" in raw else f"http://{raw}").hostname or raw
    label = host.split(".")[0] if "." in host else host
    return host, label


def extract_features(domain: str) -> dict[str, float]:
    """Возвращает числовые признаки домена. Всегда одинаковый результат для одного входа."""
    host, label = _extract_label(domain)
    n = max(len(label), 1)
    return {
        "domain_length": float(len(host)),
        "label_length": float(len(label)),
        "entropy": shannon_entropy(label),
        "n_digits": float(sum(c.isdigit() for c in label)),
        "digit_ratio": float(sum(c.isdigit() for c in label) / n),
        "n_hyphens": float(label.count("-")),
        "n_dots": float(host.count(".")),
        "n_unique_chars": float(len(set(label))),
        "max_consonant_run": float(max_consonant_run(label)),
        "vowel_ratio": float(sum(c in _VOWELS for c in label) / n),
        "has_known_word": float(any(w in label for w in _KNOWN_WORDS)),
        "label_is_hex": float(bool(_HEX_LABEL_RE.fullmatch(label))),
    }


FEATURE_NAMES: tuple[str, ...] = tuple(extract_features("example.com").keys())
