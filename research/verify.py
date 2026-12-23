"""Cross-check the pandas estimates with an independent SQLite aggregation."""
import sqlite3
import pandas as pd
from research.analyze import BASE, OUT


def verify():
    with sqlite3.connect(":memory:") as connection:
        pd.read_csv(BASE / "clusters.csv").to_sql("clusters", connection, index=False)
        sql = pd.read_sql((BASE.parent / "check.sql").read_text(), connection)
    annual = pd.read_csv(OUT / "annual.csv")
    pd.testing.assert_frame_equal(annual[sql.columns], sql, check_exact=False, atol=0.000051, rtol=0)
    print(f"SQLite matched the published outputs for {len(sql)} program-years.")


if __name__ == "__main__":
    verify()
