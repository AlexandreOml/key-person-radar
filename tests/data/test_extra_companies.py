"""Owner: data session. Companies outside the universe for natural experiments (task DR3)."""

import pandas as pd

from kpr.collect.common import load_universe
from kpr.collect.extra_companies import COMPANIES
from kpr.utils.io import REPO_ROOT


def test_extra_companies_cover_every_natural_experiment_outside_the_universe():
    ne = pd.read_csv(REPO_ROOT / "config" / "natural_experiments.csv")
    universe = {c["company_id"] for c in load_universe()}
    outside = set(ne["company_id"]) - universe
    assert outside == set(COMPANIES)
    assert not set(COMPANIES) & universe  # never mixed into the study
