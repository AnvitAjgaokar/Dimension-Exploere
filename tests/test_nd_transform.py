# dimension_explorer/tests/test_nd_transform.py
import numpy as np
from engine.nd_transform import rotation_matrix, compose_rotations, apply_transform, perspective_project_nd_to_3


def test_rotation_orthonormal():
    R = rotation_matrix(4, 0, 1, 0.7)
    RtR = R.T @ R
    assert np.allclose(RtR, np.eye(4), atol=1e-8)


def test_compose_rotations_shape():
    R = compose_rotations(5, [(0, 1, 0.3), (2, 3, 0.2)])
    assert R.shape == (5, 5)


def test_perspective_finite():
    pts = np.array([[0.5, 0.0, 0.0, 0.1], [0.0, 0.0, 0.0, -0.5]])
    proj = perspective_project_nd_to_3(pts, camera_distance=4.0)
    assert np.isfinite(proj).all()
