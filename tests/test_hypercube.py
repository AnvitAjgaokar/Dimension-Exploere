import numpy as np
import pytest
from engine.hypercube import generate_hypercube, counts_for


@pytest.mark.parametrize("n", list(range(1, 7)))
def test_vertex_edge_counts(n):
    verts, edges = generate_hypercube(n, scale=1.0)
    vc, ec = counts_for(n)
    assert verts.shape[0] == vc
    assert edges.shape[0] == ec


def test_vertices_coordinates():
    verts, _ = generate_hypercube(3, scale=2.0)
    # coordinates should be ±2
    assert set(np.unique(np.abs(verts))) == {2.0}
