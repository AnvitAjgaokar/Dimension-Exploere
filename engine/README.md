# Dimension Explorer

Interactive Python GUI that visualizes N-dimensional hypercubes from 1D → 6D. Built with **PySide6** (GUI) + **VisPy** (GPU rendering) + **NumPy** (math).

## Features
- Generate N-cube vertices & edges for `1..6` dimensions.
- Interactive 3D viewport: orbit/pan/zoom (trackball).
- Perspective & orthographic projection options.
- Auto-rotate with selectable rotation planes (default sensible planes).
- Build-sequence animation (1D → ... → N).
- W-slice slider for 4D+ hyperslice visualization.
- Export/Import basic config, Screenshot saving.
- Unit tests for core geometry and transforms.

## Quick start (Linux/macOS/Windows)
1. Install Python 3.11+.
2. Create venv:
```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
