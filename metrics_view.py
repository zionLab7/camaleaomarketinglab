import sqlite3
from contextlib import closing


def read(folder):
    path = folder / "piece_metrics.db"
    if not path.is_file():
        return {}
    try:
        with closing(
            sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=0.3)
        ) as db:
            db.row_factory = sqlite3.Row
            return {
                row["cid"]: dict(row)
                for row in db.execute("""
                SELECT cid,sum(calls) calls,sum(inputs) inputs,sum(cached) cached,sum(outputs) outputs,
                CASE WHEN count(h)=count(*) THEN sum(h) END h,
                CASE WHEN count(w)=count(*) THEN sum(w) END w,max(partial) partial
                FROM attempts WHERE cid IS NOT NULL GROUP BY cid""")
            }
    except (sqlite3.Error, ValueError):
        return {}
