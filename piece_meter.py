"""One production job per worker process. Survives retries via a separate ledger."""

import json, sqlite3, time, uuid
from contextlib import closing

state = None


def reading():
    try:
        from codex_quota import snapshot
        from quota_panel import normalized

        return normalized(snapshot())
    except Exception:
        return {}


def begin(cid):
    global state
    state = dict(cid=cid, key="", before=reading(), rows=[], start=time.time())


def bind(key):
    if state is not None:
        state["key"] = key


def attach(cid):
    if state is not None:
        state["cid"] = cid


def add(row):
    if state is not None:
        row["attempt"] = state.setdefault("id", uuid.uuid4().hex)
        row["content_id"] = state["cid"]
        state["rows"].append(row)


def delta(before, after, k):
    a, b = before.get(k, {}), after.get(k, {})
    if (
        a.get("reset")
        and a.get("reset") == b.get("reset")
        and b["reset"] > time.time()
        and b["used"] >= a["used"]
    ):
        return b["used"] - a["used"]


def end():
    global state
    job, state = state, None
    if not job:
        return
    try:
        from app import DB_PATH

        rows = job["rows"]
        cid = job["cid"]
        if not rows and not (cid and job["key"]):
            return
        after = reading() if rows else {}
        with closing(sqlite3.connect(DB_PATH.parent / "piece_metrics.db")) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS attempts(
                id TEXT PRIMARY KEY,cid INTEGER,k TEXT,started REAL,calls INTEGER,
                inputs INTEGER,cached INTEGER,outputs INTEGER,h REAL,w REAL,partial INTEGER)""")
            if rows:
                totals = [
                    sum(r.get(k, 0) for r in rows)
                    for k in ("input_tokens", "cached_input_tokens", "output_tokens")
                ]
                limits = [delta(job["before"], after, k) for k in ("300", "10080")]
                partial = int(
                    any(
                        "input_tokens" not in r or "output_tokens" not in r
                        for r in rows
                    )
                )
                db.execute(
                    "INSERT INTO attempts VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        job["id"],
                        cid,
                        job["key"],
                        job["start"],
                        len(rows),
                        *totals,
                        *limits,
                        partial,
                    ),
                )
            if cid and job["key"]:
                db.execute(
                    "UPDATE attempts SET cid=? WHERE k=? AND cid IS NULL AND started>?",
                    (cid, job["key"], time.time() - 86400),
                )
            db.execute(
                "DELETE FROM attempts WHERE cid IS NULL AND started<?",
                (time.time() - 86400,),
            )
    except Exception as exc:
        print("Medição indisponível", type(exc).__name__, flush=True)
