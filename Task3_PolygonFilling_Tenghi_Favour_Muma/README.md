# Task 3 — Polygon Filling

**Course:** Computer Graphics (CG)  
**Student:** Tenghi Favour Muma  
**Matricule:** UBA23E0303  
**Group:** Group 8  

*This implementation uses the shared :class:`Canvas` from Task 1 and works with
mathematical coordinates where the *y* axis increases upwards, as required by
the assignment.*  

## Contents

| File | Description |
|------|-------------|
| `polygon_filling.py` | Full implementation: scan-line fill (ET/AET), solid/checkerboard/diagonal patterns, non-recursive span-based seed fill, even–odd & non-zero winding rules, five-pointed star test, PNG screenshot output. |
| `star_solid.png` | Screenshot: star with **solid** fill. |
| `star_checkerboard.png` | Screenshot: star with **checkerboard** fill. |
| `star_diagonal.png` | Screenshot: star with **diagonal** fill. |
| `star_seed_fill.png` | Screenshot: star filled via **non-recursive span-based seed fill** (flood fill from center). |

## What was implemented (Favour's section of Task 3)

1. **Scan-line polygon fill** using an Edge Table (ET) and Active Edge Table (AET).
2. **Fill patterns:**
   - Solid fill
   - Checkerboard fill
   - Diagonal fill
3. **Fill rules:** even–odd and non-zero winding.
4. **Non-recursive span-based seed fill** — stack-based flood fill (no recursion, safe from stack overflow).
5. **Five-pointed star test** — the shared test shape with Jeol, rendered with all patterns.
6. **Output screenshots** — saved as PNG images.

## How to run

```bash
python3 polygon_filling.py
```

Requires: Python 3, `Pillow` (`pip install pillow`).

The script generates all four PNG screenshots in this folder.

## Shared test (with Jeol)

Both students use the **five-pointed star** as the test polygon and produce output screenshots, as required by Task 3.