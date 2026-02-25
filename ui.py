import json
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox,
    QSpinBox, QDoubleSpinBox, QFrame,
    QInputDialog
)
from PySide6.QtCore import Qt

from engine import GestureEngine
from overlay import OverlayWindow
from config_manager import ConfigManager


class MainWindow(QWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Air Control Pro")
        self.setFixedWidth(600)

        self.apply_dark_theme()

        ConfigManager.ensure_folder()

        main_layout = QVBoxLayout()
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("AIR CONTROL PRO")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        main_layout.addWidget(title)

        main_layout.addWidget(self.section_label("Profile"))

        self.profile_combo = QComboBox()
        self.profile_combo.addItems(ConfigManager.list_profiles())

        self.new_profile_btn = QPushButton("New Profile")
        self.load_btn = QPushButton("Load")
        self.save_btn = QPushButton("Save")

        profile_row = QHBoxLayout()
        profile_row.addWidget(self.profile_combo)
        profile_row.addWidget(self.new_profile_btn)
        profile_row.addWidget(self.load_btn)
        profile_row.addWidget(self.save_btn)

        main_layout.addLayout(profile_row)

        main_layout.addWidget(self.section_label("Hand Settings"))

        self.mouse_hand_combo = QComboBox()
        self.mouse_hand_combo.addItems(["left", "right"])

        self.keyboard_hand_combo = QComboBox()
        self.keyboard_hand_combo.addItems(["left", "right"])

        main_layout.addLayout(self.labeled_widget("Mouse Hand", self.mouse_hand_combo))
        main_layout.addLayout(self.labeled_widget("Keyboard Hand", self.keyboard_hand_combo))

        main_layout.addWidget(self.section_label("Sensitivity"))

        self.pinch_press = QDoubleSpinBox()
        self.pinch_press.setRange(0.01, 0.5)
        self.pinch_press.setSingleStep(0.01)

        self.pinch_release = QDoubleSpinBox()
        self.pinch_release.setRange(0.01, 0.5)
        self.pinch_release.setSingleStep(0.01)

        self.smoothing = QSpinBox()
        self.smoothing.setRange(1, 20)

        main_layout.addLayout(self.labeled_widget("Pinch Press", self.pinch_press))
        main_layout.addLayout(self.labeled_widget("Pinch Release", self.pinch_release))
        main_layout.addLayout(self.labeled_widget("Smoothing", self.smoothing))

        main_layout.addWidget(self.section_label("Overlay"))

        self.overlay_w = QSpinBox()
        self.overlay_w.setRange(300, 3840)

        self.overlay_h = QSpinBox()
        self.overlay_h.setRange(300, 2160)

        self.overlay_x = QSpinBox()
        self.overlay_x.setRange(0, 4000)

        self.overlay_y = QSpinBox()
        self.overlay_y.setRange(0, 4000)

        main_layout.addLayout(self.labeled_widget("Width", self.overlay_w))
        main_layout.addLayout(self.labeled_widget("Height", self.overlay_h))
        main_layout.addLayout(self.labeled_widget("X Position", self.overlay_x))
        main_layout.addLayout(self.labeled_widget("Y Position", self.overlay_y))

        main_layout.addWidget(self.section_label("Engine"))

        self.start_btn = QPushButton("START")
        self.stop_btn = QPushButton("STOP")

        main_layout.addWidget(self.start_btn)
        main_layout.addWidget(self.stop_btn)

        self.setLayout(main_layout)

        self.engine = None
        self.overlay = None

        self.new_profile_btn.clicked.connect(self.create_profile)
        self.load_btn.clicked.connect(self.load_profile)
        self.save_btn.clicked.connect(self.save_profile)
        self.start_btn.clicked.connect(self.start_engine)
        self.stop_btn.clicked.connect(self.stop_engine)

        if self.profile_combo.count() > 0:
            self.load_profile()

    def apply_dark_theme(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #111111;
                color: #EEEEEE;
                font-size: 14px;
            }
            QComboBox, QSpinBox, QDoubleSpinBox {
                background-color: #1e1e1e;
                border: 1px solid #333;
                padding: 5px;
            }
            QPushButton {
                background-color: #222;
                border: 1px solid #444;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #333;
            }
        """)

    def section_label(self, text):
        label = QLabel(text.upper())
        label.setStyleSheet("font-weight: bold; font-size: 15px;")
        return label

    def labeled_widget(self, text, widget):
        layout = QHBoxLayout()
        label = QLabel(text)
        label.setFixedWidth(150)
        layout.addWidget(label)
        layout.addWidget(widget)
        return layout

    def create_profile(self):
        name, ok = QInputDialog.getText(self, "New Profile", "Profile name:")
        if ok and name:
            config = ConfigManager.load_default()
            ConfigManager.save(name, config)
            self.profile_combo.clear()
            self.profile_combo.addItems(ConfigManager.list_profiles())
            self.profile_combo.setCurrentText(name)

    def load_profile(self):
        profile = self.profile_combo.currentText()
        config = ConfigManager.load(profile)

        self.mouse_hand_combo.setCurrentText(config["mouse_hand"])
        self.keyboard_hand_combo.setCurrentText(config["keyboard_hand"])
        self.pinch_press.setValue(config["pinch_press"])
        self.pinch_release.setValue(config["pinch_release"])
        self.smoothing.setValue(config["smoothing"])

        self.overlay_w.setValue(config["overlay"]["width"])
        self.overlay_h.setValue(config["overlay"]["height"])
        self.overlay_x.setValue(config["overlay"]["x"])
        self.overlay_y.setValue(config["overlay"]["y"])

    def save_profile(self):
        profile = self.profile_combo.currentText()
        config = ConfigManager.load_default()

        config["mouse_hand"] = self.mouse_hand_combo.currentText()
        config["keyboard_hand"] = self.keyboard_hand_combo.currentText()
        config["pinch_press"] = self.pinch_press.value()
        config["pinch_release"] = self.pinch_release.value()
        config["smoothing"] = self.smoothing.value()

        config["overlay"]["width"] = self.overlay_w.value()
        config["overlay"]["height"] = self.overlay_h.value()
        config["overlay"]["x"] = self.overlay_x.value()
        config["overlay"]["y"] = self.overlay_y.value()

        ConfigManager.save(profile, config)

    def start_engine(self):

        if self.engine:
            self.engine.stop()
            self.engine = None

        if self.overlay:
            self.overlay.close()
            self.overlay = None

        profile = self.profile_combo.currentText()
        config = ConfigManager.load(profile)
        self.overlay = OverlayWindow(config)
        self.overlay.show()

        self.engine = GestureEngine(config)
        self.engine.frame_ready.connect(self.overlay.update_frame)
        self.engine.start()

    def stop_engine(self):
        if self.engine:
            self.engine.stop()
            self.engine = None
        if self.overlay:
            self.overlay.close()
            self.overlay = None