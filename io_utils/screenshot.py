# dimension_explorer/io/screenshot.py
from vispy import io
from pathlib import Path
import time


def save_canvas_screenshot(canvas) -> Path:
    t = int(time.time())
    out = Path.cwd() / f"dimension_explorer_screenshot_{t}.png"
    img = canvas.render()
    io.write_png(str(out), img)
    return out
