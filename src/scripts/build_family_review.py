"""Render the saved semantic audit as a self-contained English notebook and PNG sheets."""

import base64
import os
from collections import Counter
from pathlib import Path

import nbformat
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

os.environ.setdefault("MPLCONFIGDIR", str(Path(".local/matplotlib").resolve()))
from matplotlib import font_manager

LABELS = {"same_punchline": "Shared punchline", "shared_topic_only": "Contrastive meaning",
          "different_jokes": "Different jokes", "uncertain": "Uncertain"}


def wrap(text, font, width):
    """Wrap words using the actual font width so every caption remains visible."""
    lines, line = [], ""
    for word in text.split():
        candidate = line + (" " if line else "") + word
        if line and font.getlength(candidate) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + ([line] if line else [])


def build():
    """Render the recorded judgements; this function neither labels families nor reads ratings."""
    review = pd.read_csv("reports/review/family_review.csv", keep_default_na=False)
    folder = Path("review_materials/families")
    folder.mkdir(parents=True, exist_ok=True)
    regular = font_manager.findfont("DejaVu Sans")
    bold = font_manager.findfont(font_manager.FontProperties(family="DejaVu Sans", weight="bold"))
    title, label = ImageFont.truetype(bold, 33), ImageFont.truetype(bold, 23)
    body, note = ImageFont.truetype(regular, 27), ImageFont.truetype(regular, 22)
    ink, teal = "#233342", "#147d83"
    intro = """# Do semantic families preserve the joke?

This appendix inspects **24 main-cut families, containing 78 captions from 22 drawings**.
Each sheet shows one drawing and the captions in one family; vote counts and ratings are hidden.
Exact repeated strings appear once, with ×n indicating their number of distinct source rows.
All 78 rows and their stable IDs remain in the accompanying CSV; there are 71 distinct texts.
The audit checks whether Chapter 2 can interpret differences inside a family as formulation,
rather than a change of claim, stance or comic mechanism.

## Sampling and interpretation

Families are drawn **without replacement, with probability proportional to family size**,
within three source groups. The fixed seed is 42. Twenty families come from predominantly
uneven-exposure data, two from approximately uniform exposure, and two from random contest 540.
This favours families affecting more captions. Deliberate group quotas and unequal selection
weights mean the raw label counts below are **not a population-wide purity estimate**.

The assessments are: **19 shared punchlines, 3 contrastive groups and 2 uncertain groups**.
Examples show why lexical closeness is insufficient: reassurance can become contradiction,
and an apparently longer paraphrase can add a second pun. The stricter existing cut separates
all five flagged families, but also fragments 18 of the 19 plausible shared-punchline families.
We retain the three existing cuts; this pilot does not establish a better global threshold.

The assessments were **confirmed by a project author**. The review procedure is recorded in
[the protocol](../reports/review/protocol.json); the [review table](../reports/review/family_review.csv)
preserves the initial proposals and confirmed labels. This is assisted author confirmation,
rather than a second independent annotation. Confidence is qualitative, not a calibrated probability.

## Review sheets

Read every caption with its image. A shared topic is insufficient when the assertion reverses.
An exact repeat shares a punchline but contributes no measured wording difference.
No code needs execution to view the sheets. Their generator is
`python -m src.scripts.build_family_review`; selection is implemented in `src/models/family_review.py`.
"""
    notebook = nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell(intro)])
    for row in review.itertuples():
        counts = Counter(row.captions.split("\n"))
        paragraphs = [wrap(caption + (f"  [×{count}]" if count > 1 else ""), body, 815)
                      for caption, count in counts.items()]
        reasons = wrap(row.reason, note, 1550)
        content_height = max(560, sum(len(lines)*38+22 for lines in paragraphs)+60)
        sheet = Image.new("RGB", (1700, 285+content_height+len(reasons)*32), "#fffaf1")
        draw = ImageDraw.Draw(sheet)
        draw.text((55,28), f"FAMILY {row.case_id:02d} / 24 · CARTOON {row.cartoon}", font=label, fill=teal)
        draw.text((55,68), row.title, font=title, fill=ink)
        quantity = f"{row.size} captions" + (f" · {len(counts)} distinct texts" if len(counts) < row.size else "")
        draw.text((55,118), f"{quantity} · {row.cohort}", font=note, fill="#526673")
        with Image.open(f"data/interim/corpus_bundle/images/{row.cartoon}.jpg") as original:
            image = ImageOps.contain(original.convert("RGB"), (650,545))
        sheet.paste(image,(55+(650-image.width)//2,180))
        draw.text((760,174), "CAPTIONS IN THE SAME FAMILY", font=label, fill=teal)
        y = 220
        for number, lines in enumerate(paragraphs,1):
            draw.text((760,y), f"{number}.", font=label, fill=teal)
            for line in lines:
                draw.text((820,y),line,font=body,fill=ink)
                y += 38
            y += 22
        y = 190+content_height
        draw.line((55,y,1645,y),fill="#cbd8d9",width=2)
        judgement = row.human_label or row.proposed_label
        color = teal if judgement == "same_punchline" else "#ad6831"
        draw.text((55,y+23), f"Assessment: {LABELS[judgement]} · {row.confidence} confidence", font=label, fill=color)
        y += 67
        for line in reasons:
            draw.text((55,y),line,font=note,fill=ink)
            y += 32
        path = folder / f"family_{row.case_id:02d}.png"
        sheet.save(path)
        cell = nbformat.v4.new_markdown_cell(f"![Family {row.case_id}, cartoon {row.cartoon}](attachment:{path.name})")
        cell.attachments = {path.name: {"image/png": base64.b64encode(path.read_bytes()).decode()}}
        notebook.cells.append(cell)
    nbformat.validate(notebook)
    nbformat.write(notebook, "notebooks/family_review.ipynb")
    print(f"Saved {len(review)} English review sheets and notebooks/family_review.ipynb.")


if __name__ == "__main__":
    build()
