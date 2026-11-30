"""Сборка датасета: легитимные домены (Tranco / ручной список) + синтетические DGA.

Запуск: `uv run python -m scripts.build_dataset`
Результат: data/dataset.csv (полный, gitignore) и data/sample.csv (1000 строк, коммитим).
"""

from __future__ import annotations

import csv
import io
import random
import string
import zipfile
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
SEED_FILE = DATA / "legit_seed.txt"
TRANCO_CACHE = DATA / "tranco_cache.txt"
DATASET = DATA / "dataset.csv"
SAMPLE = DATA / "sample.csv"
SEED = 42
N_PER_CLASS = 5_000
TLDS = ("com", "net", "org", "info", "xyz", "top", "ru")


def download_tranco(n: int = 10_000) -> list[str]:
    if TRANCO_CACHE.exists():
        domains = [line.strip() for line in TRANCO_CACHE.read_text().splitlines() if line.strip()]
        return domains[:n]
    url = "https://tranco-list.eu/top-1m.csv.zip"
    r = httpx.get(url, timeout=60, follow_redirects=True)
    r.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        name = z.namelist()[0]
        lines = z.read(name).decode().splitlines()
    domains = [line.split(",")[1] for line in lines]
    TRANCO_CACHE.write_text("\n".join(domains))
    return domains[:n]


def load_legit(n: int) -> list[str]:
    try:
        domains = download_tranco(n)
    except Exception:  # noqa: BLE001 — офлайн-фолбэк
        domains = []
    if len(domains) < n and SEED_FILE.exists():
        domains += [line.strip() for line in SEED_FILE.read_text().splitlines() if line.strip()]
    return domains[:n]


def _dga_random(length: int, rng: random.Random, tld: str) -> str:
    s = "".join(rng.choices(string.ascii_lowercase + string.digits, k=length))
    return f"{s}.{tld}"


def _dga_hex(length: int, rng: random.Random, tld: str) -> str:
    s = "".join(rng.choices("0123456789abcdef", k=length))
    return f"{s}.{tld}"


def _dga_consonants(length: int, rng: random.Random, tld: str) -> str:
    s = "".join(rng.choices("bcdfghjklmnpqrstvwxz", k=length))
    return f"{s}.{tld}"


def generate_dga(n: int, rng: random.Random) -> list[str]:
    generators = (_dga_random, _dga_hex, _dga_consonants)
    out: list[str] = []
    while len(out) < n:
        gen = rng.choice(generators)
        out.append(gen(rng.randint(10, 20), rng, rng.choice(TLDS)))
    return out


def build() -> None:
    rng = random.Random(SEED)
    legit = [d for d in dict.fromkeys(load_legit(N_PER_CLASS)) if "." in d][:N_PER_CLASS]
    dga = generate_dga(N_PER_CLASS, rng)
    rows = [(d, 0) for d in legit] + [(d, 1) for d in dga]
    rng.shuffle(rows)

    with DATASET.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["domain", "label"])
        writer.writerows(rows)

    sample = rows[:1_000]
    with SAMPLE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["domain", "label"])
        writer.writerows(sample)

    print(f"dataset: {DATASET} ({len(rows)} rows)")
    print(f"sample:  {SAMPLE} ({len(sample)} rows)")


if __name__ == "__main__":
    build()
