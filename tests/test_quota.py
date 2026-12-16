import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch
import app
import quota_panel as q


class QuotaTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        dbpath = patch.object(app, "DB_PATH", Path(tmp.name) / "isolated.db")
        dbpath.start()
        self.addCleanup(dbpath.stop)
        with patch.dict("os.environ", CML_ADMIN_PASSWORD="local-quota-test-password"):
            app.init_db()
        self.ts = int(time.time())
        self.ok = {
            "primary": dict(
                windowDurationMins=300, usedPercent=0, resetsAt=self.ts + 600
            ),
            "secondary": dict(
                windowDurationMins=10080, usedPercent=12, resetsAt=self.ts + 12345
            ),
            "accountId": "not-public",
        }

    def test_all_only_quota_and_keeps_work(self):
        with app.connect() as db:
            for i, (status, reason) in enumerate(
                [
                    ("draft", q.LIMIT),
                    ("draft", q.CREDIT),
                    ("draft", "Codex em pausa. 5h"),
                    ("draft", "HTTP 502"),
                    ("approved", q.LIMIT),
                    ("rejected", q.LIMIT),
                ]
            ):
                db.execute(
                    "insert into content(id,creative_run_id,kind,channel,status,title,created_at,updated_at) values(?,?,'post','Instagram',?,'test','x','x')",
                    (i, str(i), status),
                )
                db.execute(
                    "insert into creative_runs(id,kind,brief,status,error,content_id,created_at,updated_at,state_json) values(?,'post','test','failed',?,?,'x','x','{}')",
                    (str(i), reason, i),
                )
            db.execute(
                "insert into job_runs(job,status,detail,at) values('editorial_blog','error',?,?)",
                (q.LIMIT, app.now()),
            )
        with app.connect() as db:
            q.request(db, True)
        with app.connect() as db:
            q.save(
                db,
                dict(self.ok, secondary=dict(self.ok["secondary"], usedPercent=100)),
                self.ts,
            )
            self.assertEqual(q.status(db)["waiting"], 4)
            self.assertTrue(q.blocked(db))
        for data in ({}, {"primary": self.ok["primary"]}):
            with app.connect() as db:
                q.save(db, data, self.ts + 1)
                self.assertTrue(q.blocked(db))
                self.assertTrue(q.status(db)["stale"])
        with app.connect() as db:
            q.save(db, self.ok, self.ts + 2)
            self.assertFalse(q.blocked(db))
            self.assertTrue(q.retry_blog(db))
            self.assertNotIn("not-public", json.dumps(q.status(db)))
            self.assertEqual(q.status(db)["amount"], 4)
        with app.connect() as db:
            q.save(db, self.ok, self.ts + 3)
            self.assertEqual(
                [
                    r[0]
                    for r in db.execute(
                        "select id from creative_runs where status='queued' and state_json='{}' order by id"
                    )
                ],
                ["0", "1", "2"],
            )
            self.assertEqual(
                db.execute(
                    "select count(*) from audit where action='quota.resume'"
                ).fetchone()[0],
                1,
            )

    def test_cache_and_no_false_zero(self):
        with patch("codex_quota.snapshot", return_value=self.ok) as fetch:
            q.sample()
            q.sample()
            fetch.assert_called_once()
        with app.connect() as db:
            s = q.status(db)
            self.assertEqual(s["windows"]["300"]["used"], 0)
            q.save(db, {}, s["checked"] + 1)
            self.assertEqual(q.status(db)["windows"]["10080"]["used"], 12)
            self.assertTrue(q.status(db)["stale"])

    def test_rotation_and_cache(self):
        import editorial

        kinds = ["carousel"] * 6
        self.assertEqual(editorial.choose(kinds), "reel")
        self.assertEqual(editorial.choose(["reel"] + kinds), "post")
        series = []
        for _ in range(14):
            kind = editorial.choose(series)
            if series:
                self.assertNotEqual(kind, series[0])
            series.insert(0, kind)
        self.assertEqual(
            [series[:7].count(k) for k in ("carousel", "reel", "post")], [3, 2, 2]
        )
        calls = []
        for key in ("a", "a", "b"):
            editorial.checkpoint(
                "blog-write", key, lambda: calls.append(key) or {"text": key}
            )
        self.assertEqual(calls, ["a", "b"])
