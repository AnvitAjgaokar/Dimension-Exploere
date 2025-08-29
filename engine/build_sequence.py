# dimension_explorer/engine/build_sequence.py
import numpy as np
from typing import List, Tuple


def build_sequence_frames(n_target: int, steps_per_stage: int = 30) -> List[dict]:
    """
    Returns list of frames (dicts) describing progressive build steps from 1D up to n_target.
    Each frame dict contains:
      - 'dimension': int
      - 'interp': float in [0,1] describing interpolation progress for that dimension transition.
    """
    frames = []
    for dim in range(1, n_target + 1):
        for s in range(steps_per_stage):
            frames.append({"dimension": dim, "interp": s / (steps_per_stage - 1) if steps_per_stage > 1 else 1.0})
    return frames
