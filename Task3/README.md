# Task 3 - Polygon Filling

Task 3 implements polygon filling with the Edge Table (ET), Active Edge Table
(AET), solid/checkerboard/diagonal patterns, even-odd and non-zero winding
rules, and a non-recursive span-based seed fill.

## Project conventions

- Uses `Task1.shared_canvas.Canvas`.
- Uses `Task1.bresenham.bresenham_line` for polygon outlines.
- Mathematical coordinates use integer pixels with y increasing upwards.
- Every displayed pixel is written manually through `Canvas.set_pixel()`.
- No `PIL.ImageDraw`, OpenCV, Matplotlib, HTML canvas, or built-in filling
  operation is used.

## Implementation

`build_edge_table()` creates y-bucketed edges. `scanline_fill()` adds edges to
the AET, removes edges that ended after the current row, sorts intersections,
and fills horizontal spans.

The even-odd rule fills alternate pairs of intersections. The non-zero winding
rule accumulates edge directions and fills spans whose winding count is
non-zero.

The seed fill uses an explicit stack. It fills horizontal runs and searches
the rows above and below for new span starts.

## File structure

```text
Task3/
  __init__.py
  polygon.py
  demo.py
  README.md
  tests/
  outputs/
```

## Requirements

- Python 3.8 or newer
- Pillow

Install dependencies from the repository root:

```bash
python -m pip install -r Task1/requirements.txt
```

## Generate all Task 3 outputs

From the repository root, run:

```bash
python -m Task3.demo
```

This writes:

- `Task3/outputs/star_solid.png`
- `Task3/outputs/star_checkerboard.png`
- `Task3/outputs/star_diagonal.png`
- `Task3/outputs/star_even_odd.png`
- `Task3/outputs/star_nonzero_winding.png`
- `Task3/outputs/star_seed_fill.png`

All output images are generated files and are ignored by Git.

## Run tests

From the repository root:

```bash
python -m unittest discover -s Task3/tests -v
```
