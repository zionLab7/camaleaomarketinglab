"""Offline smoke test to run against a newly built image with /data on tmpfs."""

import json, subprocess, tempfile
from pathlib import Path
from PIL import Image
import app, brand, creative_pipeline as engine

app.init_db()
brand.save(
    dict(
        name="Estúdio Horizonte",
        instagram="@horizonte",
        primary="#1A2734",
        accent="#FEC34A",
        background="#F7F6F0",
    )
)
items = json.loads((Path(__file__).parent / "fixtures/content.json").read_text())
item = items[2]
base = item["slides"][0]
cards = [
    ("Como escolher um papel?", "A textura e a gramatura mudam o resultado."),
    ("Comece pelo uso", "Uma dobra e uma capa exigem decisões diferentes."),
    ("Faça o teste da dobra", "Dobre uma amostra e observe o acabamento na borda."),
    ("Compare sob a mesma luz", "Use a mesma arte nos dois papéis para comparar o contraste."),
    ("Leve uma referência", "Envie o formato e a tiragem pelo link na bio."),
]
item.update(
    format="carousel",
    composition=dict(mood="graphic", rhythm="balanced", align="start"),
    slides=[
        dict(
            base,
            title=title,
            body=body,
            eyebrow="Papel e impressão",
            layout="statement" if i % 2 == 0 else "quote",
            small="",
            note="",
            image="",
            accent="",
        )
        for i, (title, body) in enumerate(cards)
    ],
)
with tempfile.TemporaryDirectory() as folder:
    try:
        result = engine.render_piece(item, "carousel", 1, folder)
    except subprocess.CalledProcessError as exc:
        print(exc.stderr[-700:], exc.stdout[-700:])
        raise
    assert len(result["files"]) == 5
    for file in result["files"]:
        with Image.open(file) as image:
            assert image.size == (1080, 1350)
print("Rendered 5 slides at 1080x1350")
