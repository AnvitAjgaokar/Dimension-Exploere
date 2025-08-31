# dimension_explorer/render/vispy_viewport.py
import numpy as np
import time
from typing import Optional, List

from vispy import scene, app
from vispy.scene import visuals
from vispy.util.event import Event

from PySide6.QtCore import QObject

from engine.hypercube import generate_hypercube
from engine.nd_transform import (
    compose_rotations,
    perspective_project_nd_to_3,
    orthographic_project_nd_to_3,
    apply_transform,
)
from engine.build_sequence import build_sequence_frames
from io_utils.config import export_config_json, import_config_json
from io_utils.screenshot import save_canvas_screenshot


class VispyViewport(QObject):
    def __init__(self):
        super().__init__()
        # canvas + view
        self.canvas = scene.SceneCanvas(keys="interactive", parent=None, bgcolor="white", size=(800, 600))
        self.view = self.canvas.central_widget.add_view()
        self.view.camera = scene.cameras.TurntableCamera(up="y", fov=60.0, name="Camera")
        self.native_widget = self.canvas.native

        # visuals
        self._lines = visuals.Line(method="gl", antialias=True, width=2, color=(0, 0, 0, 1))
        self._markers = visuals.Markers()
        self.view.add(self._lines)
        self.view.add(self._markers)

        # state
        self.dimension = 3
        self.vertices = np.zeros((0, 3))
        self.edges = np.zeros((0, 2), dtype=int)
        self._nd_vertices = np.zeros((0, 3))
        self.projection = "Perspective"
        self.camera_distance = 4.0
        self.fps = 0.0
        self._last_time = time.time()
        self.auto_rotate = True
        self._angle = 0.0
        self.active_planes: List[str] = []
        self.wslice = 0.0
        self.show_vertices_flag = True
        self.show_edges_flag = True
        self.dark_mode = False

        # animation / build
        self._build_frames = []
        self._build_index = 0

        # set default
        self.update_geometry(3)

        # start timer
        self._timer = app.Timer(interval=1 / 60.0, connect=self.on_timer, start=True)

    # ---------- External API ----------
    def set_dimension(self, n: int) -> None:
        if n == self.dimension:
            return
        self.dimension = n
        self.update_geometry(n)

    def set_projection(self, text: str) -> None:
        self.projection = text

    def set_auto_rotate(self, value: bool) -> None:
        self.auto_rotate = value

    def set_wslice(self, t: float) -> None:
        self.wslice = float(np.clip(t, -2.0, 2.0))
        self.update_geometry(self.dimension)

    def set_dark_mode(self, enabled: bool) -> None:
        self.dark_mode = enabled
        self._update_theme()

    def show_vertices(self, show: bool) -> None:
        self.show_vertices_flag = show
        self._markers.visible = show

    def show_edges(self, show: bool) -> None:
        self.show_edges_flag = show
        self._lines.visible = show

    def reset_view(self) -> None:
        self.view.camera.center = (0, 0, 0)
        self.view.camera.scale_factor = 2.0
        self.view.camera.azimuth = 30
        self.view.camera.elevation = 30

    def screenshot(self) -> None:
        path = save_canvas_screenshot(self.canvas)
        print("Saved screenshot to", path)

    def export_config(self) -> None:
        cfg = {
            "dimension": self.dimension,
            "projection": self.projection,
            "auto_rotate": self.auto_rotate,
            "wslice": self.wslice,
            "dark_mode": self.dark_mode,
        }
        export_config_json(cfg)

    def import_config(self) -> None:
        cfg = import_config_json()
        if not cfg:
            return
        self.set_dimension(int(cfg.get("dimension", self.dimension)))
        self.set_projection(cfg.get("projection", self.projection))
        self.set_auto_rotate(bool(cfg.get("auto_rotate", self.auto_rotate)))
        self.set_wslice(float(cfg.get("wslice", self.wslice)))
        self.set_dark_mode(bool(cfg.get("dark_mode", self.dark_mode)))

    def play_build_sequence(self) -> None:
        self._build_frames = build_sequence_frames(self.dimension, steps_per_stage=25)
        self._build_index = 0

    # ---------- Internal ----------
    def update_geometry(self, n: int) -> None:
        verts_nd, edges = generate_hypercube(n, scale=1.0)

        # Hyperslice for n >= 4
        if n >= 4:
            w = verts_nd[:, 3]

            # if wslice is default (0.0) show full hypercube; else apply a tighter slice tolerance
            if np.isclose(self.wslice, 0.0):
                tol = np.max(np.abs(w)) + 1e-6
            else:
                tol = 0.6

            mask = np.abs(w - self.wslice) <= tol
            idx_map = -np.ones(len(verts_nd), dtype=int)
            idx_map[mask] = np.arange(mask.sum(), dtype=int)
            verts_nd = verts_nd[mask]

            edges_masked = []
            for a, b in edges:
                if idx_map[a] != -1 and idx_map[b] != -1:
                    edges_masked.append((idx_map[a], idx_map[b]))
            edges = np.array(edges_masked, dtype=int) if edges_masked else np.zeros((0, 2), dtype=int)

        self._nd_vertices = verts_nd
        self.edges = edges
        self.vertices = self._project_vertices(verts_nd)
        self._update_visuals()

    def _project_vertices(self, verts_nd: np.ndarray) -> np.ndarray:
        n = verts_nd.shape[1] if verts_nd.size else 0
        if n == 0:
            return np.zeros((0, 3))

        if self.auto_rotate:
            self._angle += 0.01
            planes = []
            if n >= 2:
                planes.append((0, 1, self._angle))
            if n >= 3:
                planes.append((0, min(2, n - 1), self._angle / 2.0))
            if n >= 4:
                planes.append((2, 3, self._angle / 1.7))
            transform = compose_rotations(n, planes)
            self.active_planes = [f"{i}{j}" for (i, j, _) in planes]
        else:
            transform = None
            self.active_planes = []

        p = apply_transform(verts_nd, transform)

        if self.projection == "Orthographic":
            return orthographic_project_nd_to_3(p)

        # use backward-compatible camera_distance-based perspective (returns 3D coords)
        return perspective_project_nd_to_3(p, camera_distance=self.camera_distance)

    def _update_theme(self) -> None:
        """Update canvas background and visual colors based on theme."""
        if self.dark_mode:
            self.canvas.bgcolor = "black"
        else:
            self.canvas.bgcolor = "white"
        self._update_visuals()

    def _update_visuals(self) -> None:
        # Vertices
        if self.vertices.shape[0] > 0:
            if self.dark_mode:
                vertex_color = (0.9, 0.2, 0.2, 1)  # Red for dark mode
            else:
                vertex_color = (0.2, 0.2, 0.9, 1)  # Blue for light mode
            
            self._markers.set_data(
                self.vertices,
                size=6,
                edge_width=0.5,
                face_color=vertex_color,
            )
            self._markers.visible = self.show_vertices_flag
        else:
            self._markers.visible = False
            self._markers.set_data(np.zeros((0, 3)))

        # Edges
        if self.edges.shape[0] > 0 and self.vertices.shape[0] > 0:
            if self.dark_mode:
                edge_color = (0.9, 0.9, 0.0, 1)  # Yellow for dark mode
            else:
                edge_color = (0, 0, 0, 1)  # Black for light mode
                
            segments = np.array([[self.vertices[a], self.vertices[b]] for a, b in self.edges])
            self._lines.set_data(pos=segments.reshape(-1, 3), connect="segments", color=edge_color)
            self._lines.visible = self.show_edges_flag
        else:
            self._lines.visible = False
            self._lines.set_data(np.zeros((0, 3)))

    def on_timer(self, event: Optional[Event] = None) -> None:
        t0 = time.time()
        if self._build_frames:
            frame = self._build_frames[self._build_index]
            dim = frame["dimension"]
            # Don't directly modify self.dimension here - let the UI handle it
            # This prevents the dimension from being overridden when auto-rotate is toggled
            self.update_geometry(dim)
            self._build_index += 1
            if self._build_index >= len(self._build_frames):
                self._build_frames = []
                # Reset to the original dimension after build sequence completes
                self.update_geometry(self.dimension)
        else:
            if self._nd_vertices.size != 0:
                self.vertices = self._project_vertices(self._nd_vertices)
                self._update_visuals()

        dt = time.time() - self._last_time
        if dt > 1e-6:
            self.fps = 0.9 * self.fps + 0.1 * (1.0 / dt)
        self._last_time = time.time()
