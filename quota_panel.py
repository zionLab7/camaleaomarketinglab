"""The editorial process owns the Codex session. The dashboard reads only SQLite."""

import json
import os
import threading
import time
from app import audit, connect, now

LIMIT = "Limite de uso do Codex. Nova tentativa em duas horas."
CREDIT = "Workspace sem créditos. Verifique o saldo com o administrador. Nova tentativa em duas horas."
WAIT = "Codex em pausa."
ELIGIBLE = """ FROM creative_runs r JOIN content c ON c.creative_run_id=r.id AND c.id=r.content_id
 WHERE r.status='failed' AND c.status='draft' AND c.published_at IS NULL
 AND (r.error IN (?,?) OR r.error LIKE 'Codex em pausa.%' OR r.error LIKE 'Codex sem créditos%')"""


def install(db):
    db.execute("""CREATE TABLE IF NOT EXISTS quota_panel(
        id INTEGER PRIMARY KEY CHECK(id=1), windows TEXT DEFAULT '{}',
        checked INTEGER DEFAULT 0, attempted INTEGER DEFAULT 0, requested INTEGER DEFAULT 0,
        blocked INTEGER DEFAULT 0, resume INTEGER DEFAULT 0, resumed INTEGER DEFAULT 0,
        amount INTEGER DEFAULT 0, blog INTEGER DEFAULT 0)""")
    db.execute("INSERT OR IGNORE INTO quota_panel(id) VALUES(1)")


def normalized(raw):
    result = {}
    for name in ("primary", "secondary"):
        w = raw.get(name) or {}
        if not isinstance(w, dict):
            continue
        minutes, used, reset = (
            w.get(k) for k in ("windowDurationMins", "usedPercent", "resetsAt")
        )
        if minutes in (300, 10080) and type(used) in (int, float) and 0 <= used <= 100:
            result[str(minutes)] = dict(
                used=used,
                reset=reset if type(reset) is int and 0 < reset < 1e11 else None,
            )
    return result


def pending_blog(db):
    row = db.execute(
        "SELECT status,detail FROM job_runs WHERE job='editorial_blog' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    return bool(
        row
        and row[0] == "error"
        and (row[1] in (CREDIT, LIMIT) or row[1].startswith(WAIT))
    )


def status(db):
    row = db.execute("SELECT * FROM quota_panel WHERE id=1").fetchone()
    result = dict(row)
    result["enabled"] = os.getenv("CML_CODEX_ENABLED", "false").lower()=="true"
    result["windows"] = json.loads(row["windows"])
    result["stale"] = (
        row["attempted"] > row["checked"] or time.time() - row["checked"] > 660
    )
    result["waiting"] = db.execute(
        "SELECT count(*)" + ELIGIBLE, (LIMIT, CREDIT)
    ).fetchone()[0] + int(pending_blog(db))
    return result


def request(db, resume):
    db.execute("BEGIN IMMEDIATE")
    db.execute(
        "UPDATE quota_panel SET requested=1,resume=max(resume,?) WHERE id=1",
        (int(resume),),
    )
    if resume:
        audit(
            db,
            "admin",
            "quota.request",
            "codex",
            "Retomar trabalhos interrompidos pela cota quando disponível",
        )
    return status(db)


def blocked(db):
    return bool(db.execute("SELECT blocked FROM quota_panel WHERE id=1").fetchone()[0])


def resume_ready(db, stamp):
    ids = [r[0] for r in db.execute("SELECT r.id" + ELIGIBLE, (LIMIT, CREDIT))]
    # Reuse the run and its stored steps. Do not recreate the content or approve it.
    for rid in ids:
        db.execute(
            "UPDATE creative_runs SET status='queued',error='',updated_at=? WHERE id=? AND status='failed'",
            (now(), rid),
        )
    blog = pending_blog(db)
    if ids or blog:
        audit(
            db,
            "worker",
            "quota.resume",
            "codex",
            f"{len(ids)} criações retomadas · blog pendente {int(blog)}",
        )
    db.execute(
        """UPDATE quota_panel SET resume=0,resumed=?,amount=?,blog=?
                  WHERE id=1""",
        (stamp, len(ids) + int(blog), int(blog)),
    )


def save(db, raw, stamp):
    windows = normalized(raw)
    db.execute("BEGIN IMMEDIATE")
    old = status(db)
    db.execute("UPDATE quota_panel SET attempted=?", (stamp,))
    if not windows:
        if exhausted(raw):
            db.execute("UPDATE quota_panel SET blocked=1")
        return
    full = exhausted(raw)
    # A missing window is not evidence that a previously exhausted account recovered.
    if old["blocked"] and len(windows) < 2 and not full:
        return
    db.execute(
        "UPDATE quota_panel SET checked=?,windows=?,blocked=?",
        (stamp, json.dumps(windows), int(full)),
    )
    if (
        not full
        and len(windows) == 2
        and (old["blocked"] or old["resume"] or (old["waiting"] and not old["blog"]))
    ):
        if old["blocked"]:
            db.execute(
                "INSERT INTO job_runs(job,status,detail,at) VALUES('codex_limit','ok','',?)",
                (now(),),
            )
            db.execute(
                "INSERT INTO job_runs(job,status,detail,at) VALUES('codex_credit_check','ok','Cota disponível novamente',?)",
                (now(),),
            )
        resume_ready(db, stamp)


def sample():
    from codex_quota import snapshot

    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        row = status(db)
        interval = 30 if row["requested"] else 60 if row["stale"] else 300
        if row["blocked"] and any(
            w["reset"] and row["checked"] < w["reset"] <= time.time()
            for w in row["windows"].values()
        ):
            interval = 30
        if time.time() - row["attempted"] < interval:
            return
        db.execute("UPDATE quota_panel SET requested=0")
    raw = snapshot()
    with connect() as db:
        save(db, raw or {}, int(time.time()))


def start():
    def monitor():
        while True:
            try:
                sample()
            except Exception:
                print("Leitura de limites temporariamente indisponível", flush=True)
            time.sleep(10)

    threading.Thread(target=monitor, name="quota-monitor", daemon=True).start()


def mark_limit():
    """Pause immediately, even if the status endpoint is briefly unavailable."""
    with connect() as db:
        db.execute(
            "UPDATE quota_panel SET blocked=1,requested=1,attempted=?",
            (int(time.time()),),
        )


def classify_failure():
    """Gateway errors alone never count as exhaustion."""
    from codex_quota import snapshot

    raw = snapshot() or {}
    if exhausted(raw):
        with connect() as db:
            save(db, raw, int(time.time()))
        return True
    return False


def exhausted(raw):
    return (
        any(w["used"] >= 100 for w in normalized(raw).values())
        or raw.get("rateLimitReachedType") not in (None, "none", False, "")
        or raw.get("spendControlReached") is True
    )


def retry_blog(db):
    return pending_blog(db) and bool(
        db.execute("SELECT blog FROM quota_panel WHERE id=1").fetchone()[0]
    )
