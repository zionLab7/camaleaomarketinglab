import json, os, subprocess, tempfile, time, unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from PIL import Image
import app, artwork, blog_builder, brand, business_profile as business, codex_quota, creative_store as store, editorial, library


class Editorial(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for context in [
            patch.object(app, "DB_PATH", self.root / "test.db"),
            patch.object(brand, "PATH", self.root / "brand.json"),
            patch.object(brand, "DATA", self.root),
            patch.object(library, "LIBRARY", self.root / "library"),
            patch.object(store, "LIBRARY", self.root / "library"),
            patch.dict(
                os.environ,
                {
                    "CML_APP_SECRET": "x" * 48,
                    "CML_ADMIN_PASSWORD": "x" * 32,
                    "CML_DOMAIN": "marketing.example.org",
                },
            ),
        ]:
            context.start()
            self.addCleanup(context.stop)
        app.init_db()
        brand.save(
            dict(
                name="Ateliê",
                website="https://example.org",
                excluded_topics=["venda direta", "serviço avulso"],
            )
        )

    def test_policy(self):
        self.assertTrue(editorial.blocked("Serviço-avulso"))
        self.assertFalse(editorial.blocked("Vendas consultivas"))
        with self.assertRaises(ValueError):
            editorial.check_piece(dict(slides=[dict(title="Venda", body="direta?")]))

    def test_verified_open(self):
        item = dict(
            type="web_search",
            results=[
                dict(type="text_result", ref_id="turn1view2", url="https://example.org/a"),
                dict(type="text_result", ref_id="turn1search0", url="https://example.org/b"),
            ],
        )
        opened = editorial.trace(json.dumps(dict(type="item.completed", item=item)))
        self.assertEqual(opened, {"https://example.org/a"})
        sources = [
            dict(title="Exemplo", claim="Dados", question="Qual material?", url="https://example.org/" + x)
            for x in "ab"
        ]
        with patch.object(editorial, "ask", return_value=({"sources": sources}, opened)):
            self.assertEqual(editorial.research("Blog", []), sources[:1])
            with self.assertRaises(RuntimeError):
                editorial.research("Blog", ["Qual material?"])

    def test_limit_window(self):
        limits = dict(
            primary=dict(windowDurationMins=300, usedPercent=100, resetsAt=int(time.time() + 300)),
            secondary=dict(windowDurationMins=10080, usedPercent=16, resetsAt=int(time.time() + 999)),
        )
        reset, detail = codex_quota.deadline(limits)
        self.assertEqual(datetime.fromisoformat(reset).timestamp(), limits["primary"]["resetsAt"] + 60)
        self.assertIn("16%", detail)
        with patch.object(codex_quota, "snapshot", return_value=limits), self.assertRaises(RuntimeError):
            editorial.account_error(subprocess.CompletedProcess([], 1, "", "workspace is out of credits"))
        with app.connect() as db:
            self.assertIn("5h", editorial.account(db))
            db.execute("UPDATE codex_reset SET until_at='2020-01-01T00:00:00+00:00'")
            self.assertFalse(editorial.account(db))

    def test_no_secret(self):
        with app.connect() as db:
            business.configure(db, dict(client_id="abcde-client", client_secret="test-private-value"))
            self.assertNotIn("test-private-value", json.dumps(business.overview(db)))
            self.assertNotIn(
                "test-private-value",
                db.execute("SELECT value FROM settings WHERE name='business_oauth_config'").fetchone()[0],
            )
            link = business.authorize(db, "session")
            params = parse_qs(urlsplit(link).query)
            self.assertEqual(
                params["redirect_uri"], ["https://marketing.example.org/api/growth/business/callback"]
            )
            with self.assertRaises(ValueError):
                business.oauth_callback(db, params, "other-session")

    def test_google_review(self):
        with app.connect() as db:
            db.execute("INSERT INTO business_locations VALUES('shop','Loja',1)")
            db.execute(
                "INSERT INTO business_reviews(name,location,reviewer,stars,comment,source_hash,updated_at) VALUES('a','shop','Pessoa',5,'Muito bom','hash',?)",
                (app.now(),),
            )
        business.draft_reviews(
            lambda *_: dict(comment="Obrigado pelo carinho!", classification="positive", publish_safe=True)
        )
        with app.connect() as db:
            self.assertEqual(db.execute("SELECT status FROM business_reviews").fetchone()[0], "review")
            with self.assertRaises(ValueError):
                business.create_post(
                    db,
                    dict(location="shop", summary="Nova publicação", url="https://different.example.com"),
                )

    def test_cover(self):
        title = "Como escolher um material durável para a primeira peça?"
        cover, image, label = artwork.make_cover(title, self.root, False)
        with Image.open(cover) as im:
            self.assertEqual(im.size, (1440, 810))
        with app.connect() as db:
            cid = db.execute(
                "INSERT INTO content(kind,title,channel,summary,body,status,source_url,created_at,updated_at) VALUES('blog',?,'Blog',?,?,'approved',?,?,?)",
                (
                    title,
                    "Descrição",
                    "Texto útil. " * 60,
                    "https://example.org/reference",
                    app.now(),
                    app.now(),
                ),
            ).lastrowid
            db.execute(
                "INSERT INTO article_art VALUES(?,?,?,?)",
                (cid, cover.name, artwork.hashlib.sha256(cover.read_bytes()).hexdigest(), "{}"),
            )
        blog_builder.build(self.root / "site", cid)
        self.assertEqual(len(list((self.root / "site").glob("*/cover.jpg"))), 1)
        cover.write_bytes(b"invalid")
        with self.assertRaises(ValueError):
            artwork.approved_art(cid)

    def test_replacement_preserves_old_and_starts_blank(self):
        with app.connect() as db:
            cid = db.execute(
                "INSERT INTO content(kind,title,channel,summary,body,status,created_at,updated_at) VALUES('post','Antigo','Instagram','','','review',?,?)",
                (app.now(), app.now()),
            ).lastrowid
            rid = store.replace(db, cid)
            self.assertEqual(db.execute("SELECT status FROM content").fetchone()[0], "rejected")
            self.assertEqual(
                tuple(
                    db.execute("SELECT status,state_json FROM creative_runs WHERE id=?", (rid,)).fetchone()
                ),
                ("queued", "{}"),
            )
            with self.assertRaises(ValueError):
                store.replace(db, cid)
