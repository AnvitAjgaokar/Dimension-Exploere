# dimension_explorer/ui/main_window.py
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QSplitter,
    QLabel,
    QFrame,
    QMessageBox,
)
from PySide6.QtCore import Qt, QTimer

from .controls_panel import ControlsPanel
from render.vispy_viewport import VispyViewport


class MainWindow(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Dimension Explorer")
        self.setMinimumSize(1000, 600)

        self.splitter = QSplitter(Qt.Horizontal, self)

        # Left: controls
        self.controls = ControlsPanel()
        left_frame = QFrame()
        left_layout = QVBoxLayout(left_frame)
        left_layout.addWidget(self.controls)
        left_layout.addStretch()

        # Right: viewport
        try:
            self.viewport = VispyViewport()
        except Exception as e:
            QMessageBox.critical(
                self, "Renderer Error", f"Failed to initialize renderer:\n{e}"
            )
            raise

        self.splitter.addWidget(left_frame)
        self.splitter.addWidget(self.viewport.native_widget)
        self.splitter.setStretchFactor(1, 1)
        self.splitter.setSizes([300, 700])

        layout = QHBoxLayout(self)
        layout.addWidget(self.splitter)

        # Wire up controls -> viewport
        self.controls.dimension_slider.valueChanged.connect(self.on_dimension_changed)
        self.controls.auto_rotate_checkbox.toggled.connect(self.on_auto_rotate_toggled)
        self.controls.dark_mode_checkbox.toggled.connect(self.on_dark_mode_toggled)
        self.controls.projection_combo.currentTextChanged.connect(self.on_projection_changed)
        self.controls.wslice_slider.valueChanged.connect(self.on_wslice_changed)
        self.controls.build_button.clicked.connect(self.on_build_sequence)
        self.controls.reset_view_button.clicked.connect(self.viewport.reset_view)
        self.controls.screenshot_button.clicked.connect(self.viewport.screenshot)
        self.controls.export_button.clicked.connect(self.viewport.export_config)
        self.controls.import_button.clicked.connect(self.viewport.import_config)
        self.controls.show_vertices_checkbox.toggled.connect(self.on_toggle_vertices)
        self.controls.show_edges_checkbox.toggled.connect(self.on_toggle_edges)

        # status HUD
        self.hud = QLabel()
        bottom_layout = QVBoxLayout()
        bottom_layout.addWidget(self.hud)
        left_layout.addLayout(bottom_layout)

        # Timer to update HUD + drive animations
        self.timer = QTimer()
        self.timer.setInterval(100)  # 10Hz HUD update
        self.timer.timeout.connect(self.update_hud)
        self.timer.start()

        # initialize viewport with defaults
        self.viewport.set_dimension(self.controls.dimension)
        self.viewport.set_projection(self.controls.projection)
        self.viewport.set_auto_rotate(self.controls.auto_rotate)
        self.viewport.set_dark_mode(self.controls.dark_mode)

    def on_dimension_changed(self, val: int) -> None:
        self.controls.dimension = val
        self.viewport.set_dimension(val)
        # adjust W-slice availability
        self.controls.set_wslice_enabled(val >= 4)

    def on_auto_rotate_toggled(self, enabled: bool) -> None:
        self.controls.auto_rotate = enabled
        self.viewport.set_auto_rotate(enabled)

    def on_dark_mode_toggled(self, enabled: bool) -> None:
        self.controls.dark_mode = enabled
        self.viewport.set_dark_mode(enabled)

    def on_projection_changed(self, text: str) -> None:
        self.viewport.set_projection(text)

    def on_wslice_changed(self, val: int) -> None:
        # slider returns 0..100, map to -1..1
        t = (val / 50.0) - 1.0
        self.viewport.set_wslice(t)

    def on_build_sequence(self) -> None:
        self.viewport.play_build_sequence()

    def on_toggle_vertices(self, show: bool) -> None:
        self.viewport.show_vertices(show)

    def on_toggle_edges(self, show: bool) -> None:
        self.viewport.show_edges(show)

    def update_hud(self) -> None:
        n = self.controls.dimension
        vc = 2 ** n
        ec = n * 2 ** (n - 1) if n >= 1 else 0
        fps = self.viewport.fps
        rot_planes = ", ".join(self.viewport.active_planes) if hasattr(self.viewport, "active_planes") else ""
        self.hud.setText(f"Dimension: {n} | Vertices: {vc} | Edges: {ec} | FPS: {fps:.1f} | Planes: {rot_planes}")
