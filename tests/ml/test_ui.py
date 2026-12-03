"""Owner: ml session. Person carousel and HTML helpers of the redesigned app (app/ui.py)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app"))

import ui  # noqa: E402


def _scores():
    rows = []
    for name, pid, v in (("zoe Zed", "z", 20.0), ("Alan Able", "a", 1.0), ("Mia Mid", "m", 9.0)):
        for year, shift in ((2022, 0.0), (2023, 0.5)):
            rows.append({"person_id": pid, "person_name": name, "company_id": f"C{pid}",
                         "company_name": f"Co {pid}", "role": "CEO", "year": year,
                         "v_pct": v + shift, "bench_pct": 5.0})
    rows.append({"person_id": "n", "person_name": "No V", "company_id": "Cn",
                 "company_name": "Co n", "role": "CEO", "year": 2023, "v_pct": np.nan,
                 "bench_pct": np.nan})
    return pd.DataFrame(rows)


def test_carousel_is_alphabetical_never_sorted_by_v():
    people = ui.carousel_people(_scores())
    assert people["person_name"].tolist() == ["Alan Able", "Mia Mid", "zoe Zed"]
    assert people["v_pct"].tolist() != sorted(people["v_pct"], reverse=True)
    assert (people["year"] == 2023).all()  # latest year with data
    assert "No V" not in set(people["person_name"])


def test_carousel_window_wraps_around():
    assert ui.carousel_window(5, 0) == (4, 0, 1)
    assert ui.carousel_window(5, 4) == (3, 4, 0)
    assert ui.carousel_window(5, 7) == (1, 2, 3)
    with pytest.raises(ValueError):
        ui.carousel_window(0, 0)


def test_only_the_front_card_shows_v():
    people = ui.carousel_people(_scores())
    markup = ui.carousel_html(people, 1)
    assert markup.count("stock-level estimate") == 1
    assert "V 9.5% · stock-level estimate" in markup
    assert "Benchmark (volatility only) 5.0%" in markup
    assert markup.index("Alan Able") < markup.index("Mia Mid") < markup.index("zoe Zed")


def test_initials_and_escaping():
    assert ui.initials("Jensen Huang") == "JH"
    assert ui.initials("Patrick Pouyanné") == "PP"
    assert ui.initials("Madonna") == "M"
    assert ui.initials("") == "?"
    assert "<script>" not in ui.avatar("<script>x</script>")
    assert "&lt;b&gt;" in ui.card("<b>", "1", "")


def test_dots_mark_the_current_position():
    dots = ui.dots_html(20, 12)
    assert "13 / 20" in dots and dots.count("class='on'") == 1
