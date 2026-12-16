"""Write the Task 4 solar-system frames and GIF.

Run from the repository root:

    python -m Task4.demo
"""

import os
import sys

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from Task4.animation import generate_animation


def main():
    """Generate the default 36-frame solar system."""
    result = generate_animation()
    print(f"Wrote {len(result.frame_paths)} frames to {result.output_dir}")
    for gif_path in result.gif_paths:
        print(f"Wrote {gif_path}")
    return result


if __name__ == "__main__":
    main()
