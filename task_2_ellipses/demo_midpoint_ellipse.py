"""Draw Task 2 ellipse and circle outputs.

Run from the project root with:
    py -3.14 task_2_ellipses/demo_midpoint_ellipse.py
"""

from pathlib import Path

from midpoint_ellipse import Canvas, midpoint_circle, midpoint_ellipse

OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def draw_test_case():
    """Draw the lecturer's exact ellipse test case: r=8, r_y=6."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    canvas = Canvas(40, 40, origin_x=20, origin_y=20)
    print("Lecturer ellipse test case: centre (0, 0), r = 8, r_y = 6")
    midpoint_ellipse(canvas, 0, 0, 8, 6, verbose=True)

    output_path = OUTPUT_DIR / "test_case_ellipse_8x6.png"
    canvas.save_canvas(str(output_path))
    return output_path


def draw_ellipse_demo():
    OUTPUT_DIR.mkdir(exist_ok=True)
    canvas = Canvas(500, 360, origin_x=250, origin_y=180)
    midpoint_ellipse(canvas, 0, 0, 160, 100, colour=(0, 0, 0))

    output_path = OUTPUT_DIR / "ellipse_demo.png"
    canvas.save_canvas(str(output_path))
    return output_path


def draw_circle_demo():
    OUTPUT_DIR.mkdir(exist_ok=True)
    canvas = Canvas(360, 360, origin_x=180, origin_y=180)
    midpoint_circle(canvas, 0, 0, 120, colour=(0, 0, 0))

    output_path = OUTPUT_DIR / "circle_demo.png"
    canvas.save_canvas(str(output_path))
    return output_path


if __name__ == "__main__":
    saved = [draw_test_case(), draw_ellipse_demo(), draw_circle_demo()]
    print("Saved images:")
    for path in saved:
        print(f"  {path}")
