"""Draw constrained model-designed artwork locally. No arbitrary SVG or HTML."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from io import BytesIO
import hashlib
from editorial import ask, obj, TEXT
from brand import get


def illustration(subject):
    number = {"type": "integer", "minimum": 0, "maximum": 1000}
    schema = obj(
        label=TEXT,
        shapes=dict(
            type="array",
            items=obj(
                form=dict(type="string", enum=["circle", "line", "box", "arc", "triangle"]),
                color=dict(type="string", enum=["primary", "accent", "background"]),
                left=number,
                top=number,
                right=number,
                bottom=number,
                width=number,
            ),
        ),
    )
    b = get()
    art, _ = ask(
        "illustrator",
        dict(subject=subject, colors=[b[k] for k in ("primary", "accent", "background")]),
        schema,
    )
    im = Image.new("RGB", (1000, 1000), b["background"])
    draw = ImageDraw.Draw(im)
    for part in art["shapes"][:60]:
        x, u = sorted([part["left"], part["right"]])
        y, v = sorted([part["top"], part["bottom"]])
        color = b[part["color"]]
        width = max(4, min(90, part["width"]))
        box = (x, y, u, v)
        if part["form"] == "circle":
            draw.ellipse(box, fill=color)
        elif part["form"] == "line":
            draw.line((part["left"], part["top"], part["right"], part["bottom"]), fill=color, width=width)
        elif part["form"] == "box":
            draw.rounded_rectangle(box, 24, fill=color)
        elif part["form"] == "arc":
            draw.arc(box, 15, 290, fill=color, width=width)
        else:
            draw.polygon([(x, v), ((x + u) // 2, y), (u, v)], fill=color)
    if len(im.getcolors() or []) < 2:
        raise ValueError("Ilustração sem contraste")
    return im, art["label"][:90]


def font(size):
    for path in ("DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def cover(title, image):
    b = get()
    canvas = Image.new("RGB", (1440, 810), b["primary"])
    draw = ImageDraw.Draw(canvas)
    ink = max(
        ("#ffffff", "#101010"),
        key=lambda s: abs(
            Image.new("RGB", (1, 1), s).convert("L").getpixel((0, 0)) - canvas.convert("L").getpixel((0, 0))
        ),
    )
    draw.rectangle((68, 72, 184, 85), fill=b["accent"])
    for size in range(76, 23, -2):
        face = font(size)
        lines = [""]
        for word in title.split():
            text = (lines[-1] + " " + word).strip()
            if draw.textlength(text, font=face) > 680:
                lines.append(word)
            else:
                lines[-1] = text
        body = "\n".join(lines)
        x, y, w, h = draw.multiline_textbbox((0, 0), body, font=face, spacing=14)
        if w <= 690 and h <= 490:
            break
    else:
        raise ValueError("Título não cabe na capa")
    draw.multiline_text((68, 375 - h // 2), body, font=face, fill=ink, spacing=14)
    for size in range(33, 9, -1):
        if draw.textlength(b["name"], font=font(size)) <= 680:
            break
    draw.text((68, 696), b["name"], font=font(size), fill=ink)
    canvas.paste(ImageOps.contain(image, (620, 620)), (794, 95))
    return canvas


def make_cover(title, folder, generate=True):
    root = Path(folder) / "covers"
    root.mkdir(parents=True, exist_ok=True)
    if generate:
        image, label = illustration(title)
    else:
        image = Image.new("RGB", (620, 620), get()["background"])
        d = ImageDraw.Draw(image)
        for i in range(4):
            d.arc(
                (40 + i * 54, 40 + i * 54, 580 - i * 54, 580 - i * 54),
                30,
                310,
                fill=get()["accent"] if i % 2 else get()["primary"],
                width=36,
            )
        label = "Composição editorial"
    buf = BytesIO()
    cover(title, image).save(buf, "JPEG", quality=93)
    data = buf.getvalue()
    path = root / (hashlib.sha256(data).hexdigest() + ".jpg")
    path.write_bytes(data)
    return path, image, label


def retain(image, label):
    from library import upload
    import base64

    buf = BytesIO()
    image.save(buf, format="PNG")
    return upload(
        dict(
            data=base64.b64encode(buf.getvalue()).decode(),
            title=label,
            illustrative=True,
            rights_confirmed=True,
            ai_generated=True,
        )
    )


def approved_art(content_id):
    import app

    with app.connect() as db:
        row = db.execute(
            "SELECT filename,digest FROM article_art WHERE content_id=?", (content_id,)
        ).fetchone()
    if not row:
        return None
    path = app.DB_PATH.parent / "covers" / Path(row[0]).name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != row[1]:
        raise ValueError("Capa alterada ou indisponível")
    return path


def curate(subject):
    """At most one additional attempt per local day, even after restart."""
    from app import connect, now
    from editorial_calendar import current_time
    from editorial import account, blocked

    if blocked(subject):
        return
    key = "illustration_" + current_time().date().isoformat()
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        if account(db) or db.execute("SELECT 1 FROM job_runs WHERE job=?", (key,)).fetchone():
            return
        db.execute(
            "INSERT INTO job_runs(job,status,detail,at) VALUES(?,'ok','Curadoria iniciada',?)", (key, now())
        )
    try:
        import tempfile

        image, label = illustration(subject)
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "illustration.png"
            image.save(file)
            review, _ = ask(
                "art-review",
                dict(subject=subject, label=label),
                obj(approved={"type": "boolean"}),
                images=[file],
            )
        if not review["approved"] or blocked(label):
            raise ValueError("Imagem retida")
        asset = retain(image, label)
        status, detail = "ok", "Ilustração salva em " + asset["id"]
    except Exception:
        status, detail = "error", "Nenhuma ilustração adicionada. A peça permanece na fila de revisão."
    with connect() as db:
        db.execute("UPDATE job_runs SET status=?,detail=? WHERE job=?", (status, detail, key))
