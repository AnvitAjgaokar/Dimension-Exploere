# dimension_explorer/engine/hypercube.py
from itertools import product
import numpy as np
from typing import Tuple, List


def generate_hypercube(n: int, scale: float = 1.0) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate vertices and edges for an n-cube.

    Returns
    -------
    vertices : (V, n) array of coordinates (each coordinate is ±scale)
    edges : (E, 2) array of vertex index pairs
    """
    if n < 1:
        return np.zeros((0, 0)), np.zeros((0, 2), dtype=int)

    # Use ±1 scaled coordinates for symmetry about origin
    verts = np.array(list(product([-scale, scale], repeat=n)), dtype=float)
    V = len(verts)
    # Build edges: pairs of vertices that differ in exactly one coordinate
    edges = []
    for i in range(V):
        for j in range(i + 1, V):
            # Hamming distance
            diff = np.count_nonzero(verts[i] != verts[j])
            if diff == 1:
                edges.append((i, j))
    edges = np.array(edges, dtype=int)
    return verts, edges


# Convenience: counts
def counts_for(n: int):
    return 2 ** n, n * 2 ** (n - 1) if n >= 1 else 0
