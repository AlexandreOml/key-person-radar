"""Display names of the tracked leaders: cleaning and surname order.

Owner: ml session. Names come from Wikipedia page titles, so a few carry a disambiguation
suffix ("Kevin Johnson (American businessman)"). The app shows them without it, and every list
of persons (home carousel, leader grid) is in alphabetical order of surname, never by V.
"""

from __future__ import annotations

import re
import unicodedata

import pandas as pd

# A trailing "(...)" is a Wikipedia disambiguation, never part of a person's name.
_SUFFIX = re.compile(r"\s*\([^()]*\)\s*$")
# Generational suffixes are not surnames ("Martin Luther King Jr." sorts under K).
_GENERATIONAL = {"jr", "sr", "ii", "iii", "iv"}


def clean_name(name) -> str:
    """Drop Wikipedia disambiguation suffixes.

    "Matthias Müller (businessman)" -> "Matthias Müller".
    """
    text = str(name).strip()
    while True:
        stripped = _SUFFIX.sub("", text)
        if stripped == text or not stripped:
            return text
        text = stripped


def _fold(text: str) -> str:
    """Lowercase ASCII letters only, for sorting ("Lütke" -> "lutke", "O'Leary" -> "oleary")."""
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", ascii_text.lower())


def surname(name) -> str:
    """Last word of the cleaned name, skipping "Jr."-style suffixes."""
    words = clean_name(name).split()
    while len(words) > 1 and _fold(words[-1]) in _GENERATIONAL:
        words = words[:-1]
    return words[-1] if words else ""


def surname_key(name) -> tuple[str, str]:
    """Sort key: folded surname, then folded full name (two "Brian"s stay in a fixed order)."""
    return _fold(surname(name)), _fold(clean_name(name))


def sort_by_surname(df: pd.DataFrame, name_col: str = "person_name",
                    then: tuple[str, ...] = ()) -> pd.DataFrame:
    """Rows in alphabetical order of surname, then of `then` columns (e.g. company name)."""
    keys = df[name_col].map(surname_key)
    order = pd.DataFrame({"_s": keys.str[0], "_n": keys.str[1]}, index=df.index)
    for i, col in enumerate(then):
        order[f"_t{i}"] = df[col].astype(str).str.lower()
    return df.loc[order.sort_values(list(order.columns), kind="stable").index]
