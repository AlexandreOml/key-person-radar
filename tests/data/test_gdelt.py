"""Owner: data session. GDELT query building and aggregation (tasks D5, D8, dossier §5.3)."""

import numpy as np
import pandas as pd

from kpr.collect.gdelt import alias_rows, build_daily, build_query, decide, extrapolate
from kpr.schemas import validate

TIB = 1024**4


def test_query_filters_partitions_and_reads_only_four_columns():
    sql = build_query([("jensen_huang", "jensen huang"), ("x", "o'leary")], "2019-06-01",
                      "2019-07-01")
    assert "_PARTITIONTIME >= TIMESTAMP('2019-06-01')" in sql
    assert "_PARTITIONTIME < TIMESTAMP('2019-07-01')" in sql
    assert r"'o\'leary'" in sql  # quotes are escaped
    for col in ("g.DATE", "g.Persons", "g.V2Tone", "g.DocumentIdentifier"):
        assert col in sql
    assert "SELECT *" not in sql.upper()


def test_alias_shared_by_two_persons_is_dropped():
    persons = [{"person_id": "a", "aliases": ["luca de meo", "a b"]},
               {"person_id": "b", "aliases": ["luca de meo"]}]
    assert alias_rows(persons) == [("a", "a b")]


def test_extrapolation_and_decision_rule():
    total = extrapolate(10 * 10**9, "2019-06", "2015-02-19", "2025-12-31")
    assert np.isclose(total, 10e9 * 3969 / 30)
    assert decide(0.4 * TIB, TIB, 0.5) == "GDELT"
    assert decide(0.6 * TIB, TIB, 0.5) == "FNSPID"


def test_build_daily_fills_days_without_articles_and_hides_thin_tone():
    raw = pd.DataFrame({"person_id": ["a", "a"], "date": ["2020-01-01", "2020-01-03"],
                        "n_articles": [5, 2], "tone_mean": [-1.0, 2.0],
                        "tone_neg_share": [0.6, 0.0], "tone_std": [1.0, 0.5]})
    df = build_daily(raw, ["a", "b"], "2020-01-01", "2020-01-03", 3)
    validate(df, "gdelt_daily")
    assert len(df) == 6
    a = df[df.person_id == "a"].set_index("date")
    assert a["n_articles"].tolist() == [5, 0, 2]
    assert a["tone_mean"].iloc[0] == -1.0 and np.isnan(a["tone_mean"].iloc[2])


def test_year_cap_is_just_above_the_estimate_and_never_above_the_ceiling():
    from kpr.collect.gdelt import year_cap

    est = 42_180_000_000
    cap = year_cap(est, 200 * 10**9)
    assert est < cap < est * 1.01  # room for BigQuery's MB rounding, nothing more
    assert year_cap(est, 40 * 10**9) == 40 * 10**9


def test_year_query_starts_at_the_first_gkg_day_and_divides_safely():
    from kpr.collect.gdelt import year_query

    sql = year_query(2015, [("p", "jane doe")])
    assert "TIMESTAMP('2015-02-19')" in sql and "TIMESTAMP('2016-01-01')" in sql
    assert "SAFE_DIVIDE" in sql and "COUNT(DISTINCT url)" in sql


def test_a_cached_year_is_never_queried_again(tmp_path, monkeypatch):
    import kpr.collect.gdelt as G

    pd.DataFrame({"person_id": ["p"], "date": ["2019-01-01"], "n_articles": [3]}).to_parquet(
        tmp_path / "2019.parquet")
    monkeypatch.setattr(G, "raw_dir", lambda source: tmp_path)
    monkeypatch.setattr(G, "dry_run_bytes", lambda sql: (_ for _ in ()).throw(AssertionError))
    assert len(G.run_year(2019, [("p", "jane doe")], 10**9)) == 1


def test_raw_year_with_bigquery_dbdate_reads_back_in_a_fresh_process(tmp_path):
    # BigQuery returns `date` as db_dtypes' "dbdate"; pandas writes that name in the parquet
    # metadata and a later reader without db_dtypes imported failed.
    import subprocess
    import sys

    import db_dtypes  # noqa: F401  (registers "dbdate", as the BigQuery client does)

    from kpr.collect.gdelt import write_raw_year

    df = pd.DataFrame({"person_id": ["p", "p"], "n_articles": [3, 4],
                       "date": pd.Series(["2022-01-01", "2022-01-02"], dtype="dbdate")})
    legacy = tmp_path / "2021.parquet"  # as the first cached year was written
    df.to_parquet(legacy, index=False)
    fixed = tmp_path / "2022.parquet"
    write_raw_year(df, fixed)
    # The child ends with os._exit(0) after a marker: on Linux, pyarrow's threads can abort
    # the teardown of a short-lived interpreter ("terminate called without an active
    # exception", exit code -6) even though every check passed.
    code = (
        "import os, sys\n"
        "import pyarrow as pa\n"
        "pa.set_cpu_count(1); pa.set_io_thread_count(1)\n"
        "import pandas as pd\n"
        "from kpr.collect.gdelt import read_raw_year\n"
        "a = read_raw_year(sys.argv[1]); b = pd.read_parquet(sys.argv[2])\n"
        "assert str(a['date'].dtype).startswith('datetime64'), a.dtypes\n"
        "assert str(b['date'].dtype).startswith('datetime64'), b.dtypes\n"
        "assert 'db_dtypes' not in sys.modules\n"
        "print('DBDATE-READ-OK'); sys.stdout.flush(); os._exit(0)\n"
    )
    out = subprocess.run([sys.executable, "-c", code, str(legacy), str(fixed)],
                         capture_output=True, text=True)
    assert out.returncode == 0 and "DBDATE-READ-OK" in out.stdout, out.stderr
