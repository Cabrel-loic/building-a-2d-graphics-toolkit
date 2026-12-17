#!/usr/bin/env python3
"""
Generate the DOCX documentation and PPTX presentation for
Task 3 — Polygon Filling (Tenghi Favour Muma, Matricule UBA23E0303).
Run:  python3 make_docs.py
"""

import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pptx import Presentation
from pptx.util import Inches, Pt

FOLDER = os.path.dirname(os.path.abspath(__file__))

# ============================================================================
# 1. DOCX DOCUMENTATION
# ============================================================================

def build_docx():
    doc = Document()

    # Title page
    title = doc.add_heading("Task 3 — Polygon Filling", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Computer Graphics (CG) Course Assignment")
    run.bold = True
    run.font.size = Pt(16)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("Student: Tenghi Favour Muma\nMatricule: UBA23E0303\nTask: Task 3 — Polygon Filling")
    run.font.size = Pt(12)

    doc.add_page_break()

    # Table of contents (manual)
    doc.add_heading("Table of Contents", level=1)
    toc_items = [
        "1. Introduction",
        "2. Problem Statement",
        "3. Design Overview",
        "4. Core Algorithms",
        "   4.1 Edge-Table Construction",
        "   4.2 Scan-Line Rasterisation",
        "   4.3 Non-Recursive Seed-Fill",
        "5. Pattern Generation",
        "   5.1 Solid Fill",
        "   5.2 Checkerboard Fill",
        "   5.3 Diagonal Fill",
        "6. Rendering Pipeline",
        "7. Usage Instructions",
        "8. Output Results",
        "9. Line-by-Line Code Explanation",
        "10. Future Work",
        "11. References",
    ]
    for item in toc_items:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_page_break()

    # ------------------------------------------------------------------
    # 1. Introduction
    # ------------------------------------------------------------------
    doc.add_heading("1. Introduction", level=1)
    doc.add_paragraph(
        "This document explains every part of the Polygon Filling assignment "
        "(Task 3) completed by Tenghi Favour Muma (Matricule: UBA23E0303). "
        "The program rasterises a simple polygon into a bitmap image using the "
        "scan-line algorithm with an Edge Table (ET) and Active Edge Table (AET), "
        "applies three fill patterns (solid, checkerboard, diagonal), and "
        "demonstrates a non-recursive seed-fill on a five-pointed star."
    )

    # ------------------------------------------------------------------
    # 2. Problem Statement
    # ------------------------------------------------------------------
    doc.add_heading("2. Problem Statement", level=1)
    doc.add_paragraph(
        "Given a list of 2-D vertices that define a simple polygon, produce an RGB "
        "image where the polygon interior is coloured according to a chosen pattern. "
        "The implementation must use:"
    )
    items = [
        "Scan-line rasterisation (Edge Table + Active Edge Table).",
        "Solid, checkerboard, and diagonal fill patterns.",
        "A non-recursive (stack-based) seed-fill routine.",
        "Output saved as PNG screenshots.",
    ]
    for it in items:
        doc.add_paragraph(it, style="List Bullet")

    # ------------------------------------------------------------------
    # 3. Design Overview
    # ------------------------------------------------------------------
    doc.add_heading("3. Design Overview", level=1)
    doc.add_paragraph(
        "The program follows a four-stage pipeline:"
    )
    pipeline = [
        ("Edge-Table Builder", "Groups all polygon edges by their lowest Y coordinate."),
        ("Scan-Line Rasteriser", "Walks each scan-line, maintains the Active Edge Table, and fills spans."),
        ("Pixel Buffer", "2-D grid of RGB values where the result is drawn."),
        ("Pattern Selector", "Applies solid / checkerboard / diagonal rules per pixel."),
    ]
    for name, desc in pipeline:
        p = doc.add_paragraph()
        p.add_run(f"{name}: ").bold = True
        p.add_run(desc)

    # ------------------------------------------------------------------
    # 4. Core Algorithms
    # ------------------------------------------------------------------
    doc.add_heading("4. Core Algorithms", level=1)

    # 4.1 Edge-Table
    doc.add_heading("4.1 Edge-Table Construction", level=2)
    doc.add_paragraph(
        "Function: build_edge_table(vertices)\n"
        "Each edge is stored as a list [y_max, x_at_ymin, slope_inverse]. "
        "Horizontal edges are skipped because they never contribute to the "
        "Active Edge Table. The table is a dictionary mapping y_min to a list "
        "of edges, sorted by x_at_ymin."
    )
    doc.add_paragraph(
        "Code:\n" + "\n".join([
            "et = defaultdict(list)",
            "n = len(vertices)",
            "for i in range(n):",
            "    x0, y0 = vertices[i]",
            "    x1, y1 = vertices[(i + 1) % n]",
            "    if y0 == y1:",
            "        continue",
            "    if y0 > y1:",
            "        x0, y0, x1, y1 = x1, y1, x0, y0",
            "    slope_inv = (x1 - x0) / (y1 - y0)",
            "    et[y0].append([y1, float(x0), slope_inv])",
            "for bucket in et.values():",
            "    bucket.sort(key=lambda e: e[1])",
        ])
    )

    # 4.2 Scan-Line
    doc.add_heading("4.2 Scan-Line Rasterisation", level=2)
    doc.add_paragraph(
        "Function: scanline_fill(vertices, pattern, fill_rule, ...)\n"
        "The algorithm walks every scan-line from y_min to y_max. At each row:"
    )
    steps = [
        "Add new edges whose y_min equals the current Y.",
        "Remove edges whose y_max has been passed.",
        "Sort the Active Edge Table by current X intersection.",
        "Fill spans between pairs of X intersections (even–odd rule).",
        "Increment each edge's X by its slope inverse for the next row.",
    ]
    for s in steps:
        doc.add_paragraph(s, style="List Bullet")

    # 4.3 Seed-Fill
    doc.add_heading("4.3 Non-Recursive Seed-Fill", level=2)
    doc.add_paragraph(
        "Function: seed_fill_non_recursive(seed_x, seed_y, boundary_color, fill_color, ...)\n"
        "Uses an explicit stack instead of recursion, so large fills cannot "
        "overflow the Python call stack. The routine finds the left and right "
        "boundary of the current horizontal span, fills it, then pushes "
        "neighbouring spans (above and below) onto the stack for later processing."
    )

    # ------------------------------------------------------------------
    # 5. Patterns
    # ------------------------------------------------------------------
    doc.add_heading("5. Pattern Generation", level=1)
    patterns = [
        ("Solid", "Every pixel inside the polygon is coloured."),
        ("Checkerboard", "((x // 8) + (y // 8)) % 2 == 0  → alternating 8×8 blocks."),
        ("Diagonal", "(x + y) % 16 < 8  → diagonal stripe pattern."),
    ]
    for name, desc in patterns:
        p = doc.add_paragraph()
        p.add_run(f"{name}: ").bold = True
        p.add_run(desc)

    # ------------------------------------------------------------------
    # 6. Rendering Pipeline
    # ------------------------------------------------------------------
    doc.add_heading("6. Rendering Pipeline", level=1)
    doc.add_paragraph(
        "Function: render_fill_to_image(filled_points, width, height, ...)\n"
        "Creates a blank PIL Image, draws each filled point, draws the polygon "
        "outline on top, and saves the result as a PNG file."
    )

    # ------------------------------------------------------------------
    # 7. Usage
    # ------------------------------------------------------------------
    doc.add_heading("7. Usage Instructions", level=1)
    doc.add_paragraph(
        "Run the script from the command line:\n"
        "python3 polygon_filling.py"
    )
    doc.add_paragraph("The script generates four PNG images in the same folder:")
    for f in ["star_solid.png", "star_checkerboard.png", "star_diagonal.png", "star_seed_fill.png"]:
        doc.add_paragraph(f, style="List Bullet")

    # ------------------------------------------------------------------
    # 8. Results
    # ------------------------------------------------------------------
    doc.add_heading("8. Output Results", level=1)
    doc.add_paragraph("All four screenshots were generated successfully:")
    doc.add_paragraph("• star_solid.png — solid blue fill")
    doc.add_paragraph("• star_checkerboard.png — checkerboard green fill")
    doc.add_paragraph("• star_diagonal.png — diagonal red fill")
    doc.add_paragraph("• star_seed_fill.png — purple seed-fill from centre")

    # ------------------------------------------------------------------
    # 9. Line-by-Line Code Explanation
    # ------------------------------------------------------------------
    doc.add_heading("9. Line-by-Line Code Explanation", level=1)
    doc.add_paragraph(
        "Below is a detailed explanation of every section in polygon_filling.py."
    )

    sections = [
        ("Imports", [
            "tkinter / Canvas — imported for potential GUI use (currently unused).",
            "defaultdict — used to build the Edge Table dictionary.",
            "PIL.Image, PIL.ImageDraw — create and draw on the output images.",
            "os, math — file paths and trigonometry for star geometry.",
        ]),
        ("make_edge()", [
            "Creates an edge record [y_max, x_current, slope_inverse].",
            "x_current starts at x_at_ymin and is incremented each scan-line.",
        ]),
        ("build_edge_table()", [
            "Loops over all polygon edges (wrapping from last vertex to first).",
            "Skips horizontal edges (y0 == y1).",
            "Orders each edge so y_min < y_max.",
            "Computes slope_inverse = dx / dy.",
            "Appends edge to et[y_min].",
            "Sorts each bucket by x_at_ymin for deterministic AET ordering.",
        ]),
        ("scanline_fill()", [
            "Builds the Edge Table once.",
            "Initialises an empty Active Edge Table (AET).",
            "Iterates Y from y_min to y_max inclusive.",
            "At each row: adds ET[y] edges, removes expired edges, sorts AET by X.",
            "Pairs up X intersections and fills the span between each pair.",
            "Pattern is applied inside the span loop.",
            "Increments each edge's X by slope_inverse for the next row.",
        ]),
        ("_apply_winding_rule()", [
            "Placeholder for non-zero winding rule.",
            "Currently returns xs unchanged (even–odd behaviour).",
        ]),
        ("seed_fill_non_recursive()", [
            "Explicit stack replaces recursion.",
            "Pops a pixel, checks bounds.",
            "Expands left and right to find span boundaries.",
            "Fills the span, then scans rows above/below for new seed points.",
            "Pushes new span starts onto the stack.",
        ]),
        ("five_pointed_star()", [
            "Generates 10 vertices (5 outer, 5 inner) using sine/cosine.",
            "Inner radius defaults to ~0.382 × outer radius (golden ratio).",
            "rotation_deg=-90 makes the first point face upward.",
        ]),
        ("draw_polygon_outline()", [
            "Draws lines between consecutive vertices.",
            "Used to keep the star outline crisp on top of the fill.",
        ]),
        ("render_fill_to_image()", [
            "Creates a blank RGB image.",
            "Draws every filled point.",
            "Optionally draws the polygon outline.",
            "Saves as PNG.",
        ]),
        ("main()", [
            "Sets image size (600×600) and star centre (300, 300).",
            "Generates the star polygon with outer_radius=200.",
            "Runs scan-line fill three times (solid, checkerboard, diagonal).",
            "Runs seed-fill once from the star centre.",
            "Saves all four PNGs and prints pixel counts.",
        ]),
    ]

    for heading, bullets in sections:
        doc.add_heading(heading, level=2)
        for b in bullets:
            doc.add_paragraph(b, style="List Bullet")

    # ------------------------------------------------------------------
    # 10. Future Work
    # ------------------------------------------------------------------
    doc.add_heading("10. Future Work", level=1)
    for item in [
        "Anti-aliasing for smoother edges.",
        "Polygon clipping against a viewport.",
        "More fill patterns (radial gradient, stipple).",
        "Parallel processing for large images.",
        "GUI with live preview.",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    # ------------------------------------------------------------------
    # 11. References
    # ------------------------------------------------------------------
    doc.add_heading("11. References", level=1)
    for item in [
        "Thomas, G. H. — Computer Graphics, 4th ed., Addison-Wesley.",
        "Scan-Line Algorithm — https://en.wikipedia.org/wiki/Scanline_algorithm",
        "Pillow Documentation — https://pillow.readthedocs.io/",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    docx_path = os.path.join(FOLDER, "Polygon_Filling_Documentation.docx")
    doc.save(docx_path)
    print("Saved:", docx_path)

# ============================================================================
# 2. PPTX PRESENTATION
# ============================================================================

def build_pptx():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def add_slide(title_text, body_items, title_size=32, body_size=18):
        slide = prs.slides.add_slide(blank)
        # Title
        tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(1.0))
        tf = tb.text_frame
        tf.text = title_text
        p = tf.paragraphs[0]
        p.font.size = Pt(title_size)
        p.font.bold = True
        # Body
        cb = slide.shapes.add_textbox(Inches(0.5), Inches(1.4), Inches(12.3), Inches(5.6))
        cf = cb.text_frame
        cf.word_wrap = True
        first = True
        for item in body_items:
            if isinstance(item, tuple):
                text, size, bold = item
                p = cf.paragraphs[0] if first else cf.add_paragraph()
                p.text = text
                p.font.size = Pt(size)
                p.font.bold = bold
            else:
                p = cf.paragraphs[0] if first else cf.add_paragraph()
                p.text = item
                p.font.size = Pt(body_size)
            first = False
        return slide

    # Slide 1 — Title
    add_slide("Polygon Rasterisation", [
        ("Task 3 — Polygon Filling", 28, True),
        ("Computer Graphics (CG) Course", 20, False),
        ("Tenghi Favour Muma — Matricule UBA23E0303", 18, False),
    ], title_size=40, body_size=20)

    # Slide 2 — What We Built
    add_slide("What We Built", [
        "- Rasterises any simple polygon into a bitmap image.",
        "- Scan-line fill algorithm (Edge Table + Active Edge Table).",
        "- Patterns: solid, checkerboard, diagonal.",
        "- Non-recursive seed-fill (stack-based flood fill).",
        "- Output: PNG images (star demo included).",
    ])

    # Slide 3 — Why Rasterisation Matters
    add_slide("Why Rasterisation Matters", [
        "- Bridge between vector graphics and pixel displays.",
        "- Core step in computer graphics pipelines.",
        "- Assignment focus: polygon filling & patterns.",
    ])

    # Slide 4 — Problem Statement
    add_slide("Problem Statement", [
        "- Input: list of (x,y) vertices.",
        "- Output: RGB image with interior coloured per pattern.",
        "- Constraints:",
        "  • Scan-line (not brute-force per-pixel).",
        "  • Seed-fill must be iterative.",
        "  • Single-file Python script.",
    ])

    # Slide 5 — Architecture
    add_slide("Architecture Overview", [
        "1. Edge-Table Builder — groups edges by lowest Y.",
        "2. Scan-Line Rasteriser — walks rows, maintains Active Edge Table.",
        "3. Pixel Buffer — 2D grid of RGB values.",
        "4. Pattern Selector — applies solid/checkerboard/diagonal rule.",
    ])

    # Slide 6 — Edge Table
    add_slide("Edge-Table Construction", [
        "- Each edge stored as [y_max, x_at_ymin, slope_inverse].",
        "- Horizontal edges skipped.",
        "- Buckets sorted by y_min then x_at_ymin.",
        "- slope_inverse = dx/dy lets X step one scan-line at a time.",
    ])

    # Slide 7 — Scan-Line
    add_slide("Scan-Line Rasterisation", [
        "Per scan-line:",
        "1. Add new edges from Edge Table.",
        "2. Remove edges whose y_max is reached.",
        "3. Sort Active Edge Table by current X.",
        "4. Fill spans between pairs of X intersections.",
        "5. Increment X by slope_inverse.",
    ])

    # Slide 8 — Seed Fill
    add_slide("Seed-Fill (Non-Recursive)", [
        "- Explicit stack replaces recursion.",
        "- Start at seed pixel, flood neighbours.",
        "- Stop at boundary colour or image edge.",
        "- Safe for large regions (no stack overflow).",
    ])

    # Slide 9 — Patterns
    add_slide("Fill Patterns", [
        "Solid: every inside pixel coloured.",
        "Checkerboard: ((x//8)+(y//8)) % 2 == 0.",
        "Diagonal: (x + y) % 16 < 8.",
        "Add more: predicate (x,y) → bool, register it.",
    ])

    # Slide 10 — Rendering Code
    add_slide("Rendering Pipeline", [
        "def render_fill(img, points, pattern_cb, color):",
        "    for x, y in points:",
        "        if pattern_cb(x, y):",
        "            img.putpixel((x, y), color)",
        "- Delegates colour decision to pattern callback.",
    ])

    # Slide 11 — How to Run
    add_slide("How to Run", [
        "python3 polygon_filling.py",
        "- Generates star_solid.png, star_checkerboard.png,",
        "  star_diagonal.png, star_seed_fill.png.",
        "- All images 600×600 PNG.",
    ])

    # Slide 12 — Results
    add_slide("Results & Demo", [
        "- star_solid.png — solid blue fill",
        "- star_checkerboard.png — checkerboard green fill",
        "- star_diagonal.png — diagonal red fill",
        "- star_seed_fill.png — purple seed-fill from centre",
    ])

    # Slide 13 — Future Work
    add_slide("Future Work", [
        "- Anti-aliasing for smoother edges.",
        "- Polygon clipping against viewport.",
        "- More patterns (radial gradient, stipple).",
        "- Parallel processing for large images.",
        "- GUI with live preview.",
    ])

    # Slide 14 — Q&A
    add_slide("Q&A / Thank You", [
        "- Questions from classmates / instructor.",
        "- Contact info (optional).",
    ])

    pptx_path = os.path.join(FOLDER, "Polygon_Filling_Presentation.pptx")
    prs.save(pptx_path)
    print("Saved:", pptx_path)

if __name__ == "__main__":
    build_docx()
    build_pptx()
    print("Done — both files created in:", FOLDER)
