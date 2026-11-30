from __future__ import annotations

from fastapi_service.ml.features import FEATURE_NAMES, extract_features


def test_features_keys_are_stable() -> None:
    assert set(extract_features("example.com")) == set(FEATURE_NAMES)


def test_legit_domain_features() -> None:
    f = extract_features("google.com")
    assert f["n_hyphens"] == 0.0
    assert f["label_is_hex"] == 0.0
    assert f["entropy"] < 3.0
    assert f["has_known_word"] == 1.0


def test_dga_like_domain_features() -> None:
    f = extract_features("xk3j9f2q8z1m.com")
    assert f["digit_ratio"] > 0.2
    assert f["entropy"] > 3.0
    assert f["label_is_hex"] == 0.0


def test_hex_domain_is_detected() -> None:
    f = extract_features("8f14e45fceea167a5a36dedd4bea2543.xyz")
    assert f["label_is_hex"] == 1.0


def test_empty_string_is_safe() -> None:
    f = extract_features("")
    assert f["domain_length"] == 0.0
    assert f["entropy"] == 0.0
