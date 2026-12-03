#!/usr/bin/env python3
"""Sum up 3 December's world news in one image.

Generates output/entry.png (1024x1024) entirely offline with a fixed,
deterministic layout: no network access, no randomness, no timestamps,
so two runs produce byte-identical output.

News facts were verified on 2026-12-03 against Reuters, the UAE Ministry
of Foreign Affairs and IOM/ReliefWeb reporting (see transcripts.md).
All artwork is original vector-style drawing done in code; no third-party
images are used.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024


def out_path() -> Path:
    primary = Path("/output/entry.png")
    try:
        primary.parent.mkdir(parents=True, exist_ok=True)
        return primary
    except Exception:
        return Path(__file__).resolve().parent / "output" / "entry.png"


OUT = out_path()

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
F_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
F_REG = FONT_DIR / "DejaVuSans.ttf"
F_MONO = FONT_DIR / "DejaVuSansMono.ttf"

BG = (10, 18, 38)
PANEL = (17, 29, 56)
PANEL_EDGE = (43, 66, 110)
INK = (240, 244, 252)
MUTED = (168, 182, 210)
ACCENT = (255, 193, 7)

STORIES = [
    {
        "region": "UKRAINE",
        "color": (66, 133, 244),
        "headline": "Russian drones strike central Kyiv",
        "body": "Daytime drone swarms hit the capital's centre near the "
                "National Opera. At least 10 people were killed in Kyiv "
                "and 21 across Ukraine; Kyiv appealed for more air defences.",
        "source": "Source: Reuters, 2 Dec 2026",
    },
    {
        "region": "SUDAN",
        "color": (52, 199, 123),
        "headline": "UAE leaves Sudan peace 'Quad'",
        "body": "The UAE withdrew with immediate effect, citing no consensus "
                "on an unconditional ceasefire and civilian-led transition. "
                "The US urged a 60–90 day humanitarian truce.",
        "source": "Source: UAE MFA statement, 2 Dec 2026",
    },
    {
        "region": "WEST AFRICA",
        "color": (255, 122, 89),
        "headline": "Migrant boat capsizes off Mauritania",
        "body": "More than 100 people are feared dead after a boat from "
                "Senegal bound for Spain's Canary Islands capsized. "
                "The final toll remains unconfirmed.",
        "source": "Source: IOM via ReliefWeb, 2 Dec 2026",
    },
    {
        "region": "MIDDLE EAST",
        "color": (171, 124, 255),
        "headline": "Israel tests Arrow-4 defence system",
        "body": "Israel's defence ministry said the first flight test of its "
                "new Arrow-4 missile defence system succeeded, with work "
                "under way to accelerate serial production.",
        "source": "Source: Reuters, 2 Dec 2026",
    },
]


def font(path: Path, size: int):
    candidates = [
        path,
        Path("/usr/share/fonts/truetype/dejavu") / path.name,
        Path("/usr/share/fonts") / path.name,
        Path("/usr/share/fonts/TTF") / path.name,
        Path("/Library/Fonts") / path.name,
    ]
    for cand in candidates:
        try:
            return ImageFont.truetype(str(cand), size)
        except Exception:
            continue
    try:
        return ImageFont.truetype(path.name, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main() -> None:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Header band
    d.rectangle([0, 0, W, 150], fill=(13, 24, 48))
    d.rectangle([0, 150, W, 156], fill=ACCENT)
    d.ellipse([52, 42, 118, 108], outline=ACCENT, width=4)
    d.arc([52, 42, 118, 108], start=200, end=340, fill=(66, 133, 244), width=4)
    d.text((140, 40), "WORLD NEWS", font=font(F_BOLD, 52), fill=INK)
    d.text((142, 100), "Thursday · 3 December 2026 · top stories in one image",
           font=font(F_REG, 22), fill=MUTED)
    d.text((W - 52, 52), "3 DEC", font=font(F_BOLD, 34), fill=ACCENT, anchor="ra")
    d.text((W - 52, 92), "2026", font=font(F_REG, 22), fill=MUTED, anchor="ra")

    # Story cards (2 x 2 grid)
    margin, gap = 52, 24
    card_w = (W - 2 * margin - gap) // 2
    card_h = 330
    top = 190
    for i, story in enumerate(STORIES):
        x = margin + (i % 2) * (card_w + gap)
        y = top + (i // 2) * (card_h + gap)
        d.rounded_rectangle([x, y, x + card_w, y + card_h], radius=18,
                            fill=PANEL, outline=PANEL_EDGE, width=2)
        d.rounded_rectangle([x, y, x + card_w, y + 10], radius=5,
                            fill=story["color"])
        d.rectangle([x, y + 5, x + card_w, y + 10], fill=story["color"])
        d.text((x + 26, y + 30), story["region"], font=font(F_BOLD, 20),
               fill=story["color"])
        hy = y + 62
        for line in wrap(d, story["headline"], font(F_BOLD, 30), card_w - 52):
            d.text((x + 26, hy), line, font=font(F_BOLD, 30), fill=INK)
            hy += 38
        by = hy + 10
        for line in wrap(d, story["body"], font(F_REG, 21), card_w - 52):
            d.text((x + 26, by), line, font=font(F_REG, 21), fill=MUTED)
            by += 29
        d.text((x + 26, y + card_h - 38), story["source"],
               font=font(F_MONO, 16), fill=(126, 143, 176))

    # Footer
    fy = top + 2 * card_h + gap + 26
    d.line([margin, fy, W - margin, fy], fill=PANEL_EDGE, width=2)
    d.text((margin, fy + 16),
           "Facts verified 3 Dec 2026 · Reuters / UAE MFA / IOM · tolls as reported, may change",
           font=font(F_REG, 18), fill=MUTED)
    d.text((margin, fy + 46),
           "Original layout generated in code · no third-party imagery",
           font=font(F_REG, 18), fill=(126, 143, 176))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, format="PNG", optimize=False)


if __name__ == "__main__":
    main()
