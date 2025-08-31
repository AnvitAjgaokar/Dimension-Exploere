# dimension_explorer/ui/controls_panel.py
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QSlider,
    QHBoxLayout,
    QPushButton,
    QComboBox,
    QCheckBox,
)
from PySide6.QtCore import Qt


class ControlsPanel(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.dimension = 3
        self.projection = "Perspective"
        self.auto_rotate = True
        self.dark_mode = False

        layout = QVBoxLayout(self)

        # Dimension slider + value label
        dim_layout = QHBoxLayout()
        dim_label = QLabel("Dimension (1–6)")
        dim_layout.addWidget(dim_label)

        self.dimension_value_label = QLabel(str(self.dimension))
        self.dimension_value_label.setFixedWidth(20)
        dim_layout.addWidget(self.dimension_value_label)

        layout.addLayout(dim_layout)

        self.dimension_slider = QSlider(Qt.Horizontal)
        self.dimension_slider.setMinimum(1)
        self.dimension_slider.setMaximum(6)
        self.dimension_slider.setValue(self.dimension)
        self.dimension_slider.setTickInterval(1)
        self.dimension_slider.setTickPosition(QSlider.TicksBelow)
        layout.addWidget(self.dimension_slider)

        # keep dimension_value_label synced with slider
        self.dimension_slider.valueChanged.connect(
            lambda v: self.dimension_value_label.setText(str(v))
        )

        # Projection
        layout.addWidget(QLabel("Projection"))
        self.projection_combo = QComboBox()
        self.projection_combo.addItems(["Perspective", "Orthographic"])
        layout.addWidget(self.projection_combo)

        # Auto-rotate
        self.auto_rotate_checkbox = QCheckBox("Auto-Rotate")
        self.auto_rotate_checkbox.setChecked(self.auto_rotate)
        layout.addWidget(self.auto_rotate_checkbox)

        # Dark mode toggle
        self.dark_mode_checkbox = QCheckBox("Dark Mode")
        self.dark_mode_checkbox.setChecked(self.dark_mode)
        layout.addWidget(self.dark_mode_checkbox)

        # Build sequence button
        self.build_button = QPushButton("Play Build Sequence")
        layout.addWidget(self.build_button)

        # W-slice for 4D+
        layout.addWidget(QLabel("W-slice (for 4D+)"))
        self.wslice_slider = QSlider(Qt.Horizontal)
        self.wslice_slider.setMinimum(0)
        self.wslice_slider.setMaximum(100)
        self.wslice_slider.setValue(50)
        layout.addWidget(self.wslice_slider)
        self.set_wslice_enabled(False)

        # Toggles
        self.show_vertices_checkbox = QCheckBox("Show Vertices")
        self.show_vertices_checkbox.setChecked(True)
        layout.addWidget(self.show_vertices_checkbox)

        self.show_edges_checkbox = QCheckBox("Show Edges")
        self.show_edges_checkbox.setChecked(True)
        layout.addWidget(self.show_edges_checkbox)

        # Utility buttons
        row = QHBoxLayout()
        self.reset_view_button = QPushButton("Reset View")
        self.screenshot_button = QPushButton("Screenshot")
        row.addWidget(self.reset_view_button)
        row.addWidget(self.screenshot_button)
        layout.addLayout(row)

        row2 = QHBoxLayout()
        self.export_button = QPushButton("Export Config")
        self.import_button = QPushButton("Import Config")
        row2.addWidget(self.export_button)
        row2.addWidget(self.import_button)
        layout.addLayout(row2)

        layout.addStretch()

    def set_wslice_enabled(self, enabled: bool) -> None:
        self.wslice_slider.setEnabled(enabled)
