"""Owner: ml session. Display names of the app: suffix cleaning and surname order (app/names.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

APP_DIR = Path(__file__).resolve().parents[2] / "app"
sys.path.insert(0, str(APP_DIR))

import common  # noqa: E402
import names  # noqa: E402
import ui  # noqa: E402


@pytest.mark.parametrize(("raw", "clean"), [
    ("Kevin Johnson (American businessman)", "Kevin Johnson"),
    ("Matthias Müller (businessman)", "Matthias Müller"),
    ("Michael O'Leary (businessman)", "Michael O'Leary"),
    ("John Smith (CEO) (born 1960)", "John Smith"),
    ("  Jensen Huang  ", "Jensen Huang"),
    ("Michael J. Saylor", "Michael J. Saylor"),
    ("(businessman)", "(businessman)"),  # never empties a name
])
def test_clean_name_drops_disambiguation_suffixes(raw, clean):
    assert names.clean_name(raw) == clean


def test_surname_skips_suffixes_and_initials():
    assert names.surname("Kevin Johnson (American businessman)") == "Johnson"
    assert names.surname("David M. Solomon") == "Solomon"
    assert names.surname("François-Henri Pinault") == "Pinault"
    assert names.surname("Martin Luther King Jr.") == "King"
    assert names.surname("Madonna") == "Madonna"


def test_sort_by_surname_folds_accents_and_apostrophes():
    df = pd.DataFrame({"person_name": ["Elon Musk", "Tobias Lütke", "Michael O'Leary",
                                       "Matthias Müller (businessman)", "Bernard Arnault",
                                       "Ramón Laguarta", "brian Chesky", "Bob Chapek"]})
    order = names.sort_by_surname(df)["person_name"].map(names.clean_name).tolist()
    assert order == ["Bernard Arnault", "Bob Chapek", "brian Chesky", "Ramón Laguarta",
                     "Tobias Lütke", "Matthias Müller", "Elon Musk", "Michael O'Leary"]


def test_carousel_follows_surnames_not_first_names():
    rows = [("Zoe Able", "a", 3.0), ("Adam Zed", "z", 1.0), ("Kevin Johnson (businessman)", "k",
                                                              9.0)]
    scores = pd.DataFrame([{"person_id": pid, "person_name": name, "company_id": f"C{pid}",
                            "company_name": f"Co {pid}", "role": "CEO", "year": 2023,
                            "v_pct": v, "bench_pct": 5.0} for name, pid, v in rows])
    people = ui.carousel_people(scores)
    assert people["person_id"].tolist() == ["a", "k", "z"]


def test_loader_cleans_names_of_the_app_data():
    entities = common.clean_entity_names(common.load_frame("entities"))
    assert not entities["person_name"].str.contains(r"\(", regex=True).any()
    assert "Kevin Johnson" in set(entities["person_name"])
