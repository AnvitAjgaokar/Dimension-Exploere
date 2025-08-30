# dimension_explorer/engine/nd_transform.py
import numpy as np
from typing import Tuple, List, Optional


def rotation_matrix(n: int, i: int, j: int, theta: float) -> np.ndarray:
    """
    Create an n x n rotation matrix that rotates by angle theta in the plane (i, j).
    i, j are indices 0..n-1, i < j.
    """
    if i == j:
        raise ValueError("i and j must be different")
    R = np.eye(n, dtype=float)
    c = np.cos(theta)
    s = np.sin(theta)
    R[i, i] = c
    R[j, j] = c
    R[i, j] = -s
    R[j, i] = s
    return R


def compose_rotations(n: int, plane_angles: List[Tuple[int, int, float]]) -> np.ndarray:
    """
    Compose rotations given as list of (i, j, theta). Returns single transform matrix.
    Order is as given (first multiply by first).
    """
    R = np.eye(n, dtype=float)
    for i, j, theta in plane_angles:
        R = rotation_matrix(n, i, j, theta) @ R
    return R


def perspective_project_nd_to_3(points: np.ndarray, camera_distance: float = 4.0, eps: float = 1e-6) -> np.ndarray:
    """
    Simple perspective projection from R^n -> R^3 (backwards-compatible).
    - This returns 3D coordinates in camera/world space (not final 2D screen coords).
    - camera_distance is the distance of the virtual camera along the last axis.
    - For n >= 3 we treat the last axis (index n-1) as depth.
    - This is intentionally simple and compatible with VisPy's camera which does final projection.
    """
    if points.size == 0:
        return points.reshape(-1, 3)

    n = points.shape[1]
    if n < 3:
        # pad with zeros so result always has 3 columns
        pad = np.zeros((points.shape[0], 3 - n))
        return np.hstack((points, pad))

    # last coordinate is depth axis (index n-1)
    z = points[:, n - 1]
    denom = (camera_distance - z)
    denom = np.where(np.abs(denom) < eps, np.sign(denom) * eps, denom)
    factor = camera_distance / denom
    base = points[:, :3]
    projected = base * factor[:, None]
    return projected


def orthographic_project_nd_to_3(points: np.ndarray) -> np.ndarray:
    """
    Orthographic projection: take first three coordinates (pad with zeros if needed).
    """
    if points.size == 0:
        return points.reshape(-1, 3)
    n = points.shape[1]
    if n >= 3:
        return points[:, :3]
    pad = np.zeros((points.shape[0], 3 - n))
    return np.hstack((points, pad))


def apply_transform(points: np.ndarray, transform: Optional[np.ndarray]) -> np.ndarray:
    """
    Apply an (n x n) transform to points (N x n).
    """
    if transform is None:
        return points
    return points @ transform.T
