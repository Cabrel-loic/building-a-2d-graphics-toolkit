"""Generate solar-system frames and pack the saved frames into a GIF.

Each frame is a new Task 1 canvas drawn by ``renderer``. The GIF step only
opens those finished PNG files and stores them as animation frames. It does
not draw or transform the sun, the planet or the moon.
"""

import shutil
from pathlib import Path

from Task4.renderer import create_canvas, render_frame
from Task4.solar_system import SolarSystemConfig


def default_output_directory():
    """Return ``Task4/outputs/solar_system``."""
    return Path(__file__).resolve().parent / "outputs" / "solar_system"


class AnimationResult:
    """Paths written by one call to ``generate_animation``."""

    def __init__(self, output_dir, frame_paths, gif_paths):
        self.output_dir = output_dir
        self.frame_paths = list(frame_paths)
        self.gif_paths = list(gif_paths)

    @property
    def gif_path(self):
        """The GIF stored beside the frames, or None when no GIF was written."""
        if not self.gif_paths:
            return None
        return self.gif_paths[0]


def _resolve_config(config, total_frames):
    if config is None:
        frames = 36 if total_frames is None else total_frames
        return SolarSystemConfig(total_frames=frames)
    if total_frames is None:
        return config
    if total_frames == config.total_frames:
        return config
    return config.with_total_frames(total_frames)


def _gif_destinations(output_dir):
    """Return the GIF paths named by the brief.

    Frames live in ``Task4/outputs/solar_system/``. The expected tree places
    ``solar_system.gif`` in that same folder. The generation section also
    names ``Task4/outputs/solar_system.gif``. When the output folder is
    called ``solar_system``, both paths are written from the same frames.
    """
    destinations = [output_dir / "solar_system.gif"]
    if output_dir.name == "solar_system":
        external = output_dir.parent / "solar_system.gif"
        if external != destinations[0]:
            destinations.append(external)
    return destinations


def _write_gif(frame_paths, gif_path, duration_ms):
    """Pack already saved PNG frames into one GIF. No shapes are drawn here."""
    from PIL import Image

    frames = [Image.open(path).convert("RGB") for path in frame_paths]
    try:
        frames[0].save(
            gif_path,
            save_all=True,
            append_images=frames[1:],
            duration=duration_ms,
            loop=0,
        )
    finally:
        for frame in frames:
            frame.close()


def generate_animation(
    config=None,
    output_dir=None,
    total_frames=None,
    write_gif=True,
    duration_ms=100,
):
    """Draw every frame and save ``frame_001.png`` onwards.

    ``total_frames`` overrides the frame count. When it differs from the
    count already stored on ``config``, angular speeds are rescaled so the
    planet and the moon still complete the same number of revolutions.

    The default call ``generate_animation()`` writes 36 frames of the
    default solar system into ``Task4/outputs/solar_system/``.
    """
    if isinstance(duration_ms, bool) or not isinstance(duration_ms, int) or duration_ms <= 0:
        raise ValueError("duration_ms must be a positive integer.")
    if not isinstance(write_gif, bool):
        raise TypeError("write_gif must be True or False.")

    config = _resolve_config(config, total_frames)
    if output_dir is None:
        output_dir = default_output_directory()
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for stale in output_dir.glob("frame_*.png"):
        stale.unlink()

    frame_paths = []
    for frame_index in range(config.total_frames):
        canvas = create_canvas(config)
        render_frame(canvas, config, frame_index)
        filename = output_dir / f"frame_{frame_index + 1:03d}.png"
        canvas.save_canvas(str(filename))
        frame_paths.append(filename)

    gif_paths = []
    if write_gif:
        destinations = _gif_destinations(output_dir)
        _write_gif(frame_paths, destinations[0], duration_ms)
        gif_paths.append(destinations[0])
        for extra in destinations[1:]:
            shutil.copyfile(destinations[0], extra)
            gif_paths.append(extra)

    return AnimationResult(output_dir, frame_paths, gif_paths)
