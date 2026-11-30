"""Inspect editable objects, local chart workbooks and speaker notes in a PPTX."""
import argparse
import json
import re
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.opc.constants import RELATIONSHIP_TYPE as RT


def walk(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(shape.shapes)
        else:
            yield shape


def inspect_deck(path):
    deck = Presentation(path)
    pages = []
    for number, slide in enumerate(deck.slides, 1):
        counts = dict(text_boxes=0, tables=0, charts=0, charts_with_workbook=0,
                      pictures=0, other_shapes=0)
        full_image = False
        for shape in walk(slide.shapes):
            if shape.has_chart:
                counts["charts"] += 1
                rels = shape.chart.part.rels.values()
                if any(r.reltype == RT.PACKAGE and not r.is_external
                       and r.target_part.partname.lower().endswith((".xlsx", ".xls", ".xlsm", ".xlsb"))
                       for r in rels):
                    counts["charts_with_workbook"] += 1
            elif shape.has_table:
                counts["tables"] += 1
            elif shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                counts["pictures"] += 1
                # Use only top-level picture coordinates for the canvas coverage heuristic.
                if shape._element.getparent() is slide.shapes._spTree:
                    left = max(0, shape.left)
                    top = max(0, shape.top)
                    right = min(deck.slide_width, shape.left + shape.width)
                    bottom = min(deck.slide_height, shape.top + shape.height)
                    coverage = max(0, right - left) * max(0, bottom - top)
                    full_image |= coverage >= .9 * deck.slide_width * deck.slide_height
            elif shape.has_text_frame and shape.text.strip():
                counts["text_boxes"] += 1
            else:
                counts["other_shapes"] += 1
        body = ""
        if slide.has_notes_slide:
            frame = slide.notes_slide.notes_text_frame
            if frame is not None:
                body = frame.text.strip()
        duration = re.search(r"建议用时\s*[:：]?\s*(\d+)\s*秒", body)
        spoken = (body[:duration.start()] + body[duration.end():]).strip() if duration else body
        pages.append(dict(slide=number, **counts, has_notes=bool(spoken),
                          seconds=int(duration[1]) if duration else None,
                          review_full_page_picture=full_image and not any(
                              counts[key] for key in ("text_boxes", "charts", "tables"))))
    seconds = [page["seconds"] for page in pages]
    total = sum(seconds) if pages and all(s is not None for s in seconds) else None
    return dict(slides=len(pages), total_seconds=total, pages=pages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--expect-slides", type=int)
    parser.add_argument("--expect-seconds", type=int)
    parser.add_argument("--require-notes", action="store_true")
    args = parser.parse_args()
    report = inspect_deck(args.pptx)
    errors = []
    if args.expect_slides is not None and report["slides"] != args.expect_slides:
        errors.append("Unexpected slide count")
    if args.expect_seconds is not None and report["total_seconds"] != args.expect_seconds:
        errors.append("Missing or unexpected total duration")
    if args.require_notes:
        missing = [p["slide"] for p in report["pages"] if not p["has_notes"]]
        if missing:
            errors.append(f"No notes body on slides {missing}")
    print(json.dumps(dict(**report, errors=errors), ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
