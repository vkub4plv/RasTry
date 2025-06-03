# gui/main_window.py

"""
MainWindow: Central GUI for the application.

Patterns Used:
- Mediator: Central hub between widgets and business logic.
- Observer: Qt signals/slots (event-driven interaction).
- Command: Undo/redo of actions.
- Strategy/Factory: Filters and their instantiation.
- Composite: Filter queue.
- Memento: History manager and display.
- Facade: Provides a unified interface to underlying complexity.

Extensive docstrings provided for OOP, design pattern, and code clarity.
"""

from PyQt5.QtWidgets import (
    QMainWindow, QAction, QFileDialog, QLabel, QVBoxLayout, QWidget,
    QPushButton, QHBoxLayout, QComboBox, QMessageBox,
    QFormLayout, QSpinBox, QDoubleSpinBox, QLineEdit, QCheckBox,
    QGroupBox, QListWidget, QListWidgetItem, QAbstractItemView,
    QFrame, QListView, QStyle, QSizePolicy, QStackedLayout,
    QButtonGroup, QRadioButton, QGridLayout
)
from PyQt5.QtGui import QPixmap, QImage, QIcon, QFontDatabase, QFont
from PyQt5.QtCore import Qt, QTimer, QSize, QEvent

import numpy as np
import cv2
import os
from functools import partial

from gui.widgets import ScaledLabel
import resources.resources_rc

from PIL import Image

from core.image_document import ImageDocument
from core.filter_base import FilterFactory
from core.history_manager import HistoryManager
from core.command import CompositeFilterStackCommand
from myio.settings_manager import SettingsManager
from core.filter_preset import FilterPreset, FilterStack

class MainWindow(QMainWindow):
    """
    The main application window, acting as Mediator/Controller for the UI and business logic.
    """

    def __init__(self):
        """
        Initialize the window, widgets, and application state.
        """
        super().__init__()
        self.setWindowTitle("RasTry")
        self.setWindowIcon(QIcon(":/icons/app-icon.png"))

        # Load and apply custom fonts (Facade pattern for style)
        QFontDatabase.addApplicationFont(":/fonts/Inter.ttf")
        QFontDatabase.addApplicationFont(":/fonts/Inter-Italic.ttf")
        QFontDatabase.addApplicationFont(":/fonts/Knewave.ttf")
        self.setFont(QFont("Inter", 18))

        # Enable drag-and-drop for images
        self.setAcceptDrops(True)

        # Core application model state
        self.image_doc = ImageDocument()                # Proxy for image data
        self.history = HistoryManager()                 # Command/Memento manager
        self._committed_image = None                    # Last "applied" image

        # Filter queue: Composite pattern (list of (FilterPreset, instance number, visible))
        self.filter_queue = []
        self._filter_instance_counts = {}
        self._filter_name_next_number = {}

        # For undo/redo history display
        self.history_display = []   # Each: (FilterStack, description)
        self._current_history_index = -1

        # Preview timer for UI responsiveness (Observer: delayed slot)
        self.preview_timer = QTimer(self)
        self.preview_timer.setSingleShot(True)
        self.preview_timer.timeout.connect(self._do_update_preview)

        self._setup_ui()
        self._apply_global_styles()
        self.resize(1200, 870)
        self._update_filter_list()
        self.update_undo_redo_buttons()
        self.update_preset_buttons()
        self._update_filter_add_enabled()
        self.groupbox_committed.installEventFilter(self)

    # ----------------------- UI Setup and Styles ---------------------------

    def _setup_ui(self):
        """
        Build and configure the full UI layout and connect event handlers.
        """
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        outer = QVBoxLayout(self.central_widget)
        logo = QLabel("RasTry", alignment=Qt.AlignCenter)
        logo.setObjectName("logo")
        outer.addWidget(logo, 0)
        main_layout = QHBoxLayout()
        outer.addLayout(main_layout, 1)

        # -------- Left Panel: Filter controls --------
        left_panel = QVBoxLayout()
        self.filter_combo = QComboBox()
        self.filter_combo.addItem("Select a filter")
        left_panel.addWidget(self.filter_combo)

        # Parameter panel (Strategy: dynamic based on filter)
        self.param_panel = QWidget()
        self.param_panel.setObjectName("paramPanel")
        self.param_layout = QFormLayout()
        self.param_layout.setRowWrapPolicy(QFormLayout.WrapLongRows)
        self.param_panel.setLayout(self.param_layout)
        left_panel.addWidget(self.param_panel)
        self.param_widgets = {}
        self.param_panel.setVisible(False)

        # Add to queue button
        self.add_to_queue_btn = QPushButton("Add filter to queue")
        self.add_to_queue_btn.setEnabled(False)
        left_panel.addWidget(self.add_to_queue_btn)

        # Filter queue display (Composite)
        self.groupbox_queue = QGroupBox("Filter queue")
        self.groupbox_queue.setObjectName("filterQueueBox")
        self.groupbox_queue.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        groupbox_queue_layout = QVBoxLayout(self.groupbox_queue)
        groupbox_queue_layout.setContentsMargins(8, 8, 8, 8)
        groupbox_queue_layout.setSpacing(4)
        self.queue_list = QListWidget()
        self.queue_list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.queue_list.setDragDropMode(QAbstractItemView.InternalMove)
        self.queue_list.setMinimumSize(450, 208)
        self.queue_list.setDefaultDropAction(Qt.MoveAction)
        self.queue_list.setUniformItemSizes(True)
        groupbox_queue_layout.addWidget(self.queue_list)
        left_panel.addWidget(self.groupbox_queue)

        # Apply button
        self.apply_filters_btn = QPushButton("Apply filters")
        self.apply_filters_btn.setObjectName("btnApply")
        self.apply_filters_btn.setEnabled(False)
        left_panel.addWidget(self.apply_filters_btn)

        # Load and Save image buttons
        self.load_image_btn = QPushButton("Load image")
        self.load_image_btn.setObjectName("btnLoad")
        self.load_image_btn.setEnabled(True)

        self.save_image_btn = QPushButton("Save image")
        self.save_image_btn.setObjectName("btnSave")
        self.save_image_btn.setEnabled(False)

        img_io_row = QHBoxLayout()
        img_io_row.addWidget(self.save_image_btn)
        img_io_row.addWidget(self.load_image_btn)
        left_panel.addLayout(img_io_row)

        # Preset save/load
        self.save_preset_btn = QPushButton("Save filters preset")
        self.save_preset_btn.setObjectName("btnSavePreset")
        self.load_preset_btn = QPushButton("Load filters preset")
        self.load_preset_btn.setObjectName("btnLoadPreset")
        preset_row = QHBoxLayout()
        preset_row.addWidget(self.save_preset_btn)
        preset_row.addWidget(self.load_preset_btn)
        left_panel.addLayout(preset_row)
        self.save_preset_btn.clicked.connect(self.save_filter_queue)
        self.load_preset_btn.clicked.connect(self.load_filter_queue)

        # Undo/Redo
        self.undo_button = QPushButton("Undo")
        self.undo_button.setObjectName("btnUndo")
        self.redo_button = QPushButton("Redo")
        self.redo_button.setObjectName("btnRedo")
        undo_redo_row = QHBoxLayout()
        undo_redo_row.addWidget(self.undo_button)
        undo_redo_row.addWidget(self.redo_button)
        left_panel.addLayout(undo_redo_row)
        left_panel.addStretch()

        # -------- Center: Before/After images --------
        center_panel = QVBoxLayout()
        self.image_row = QHBoxLayout()

        # Original image group
        self.groupbox_committed = QGroupBox("Original")
        self.groupbox_committed.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        groupbox_committed_layout = QVBoxLayout(self.groupbox_committed)
        self.placeholder_committed = QWidget()
        self.placeholder_committed.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        ph_layout = QVBoxLayout(self.placeholder_committed)
        ph_layout.setContentsMargins(0, 0, 0, 0)
        ph_layout.setSpacing(5)
        ph_layout.setAlignment(Qt.AlignCenter)
        self.label_committed_text = QLabel("Select a file or drag and drop", alignment=Qt.AlignCenter)
        self.label_committed_text.setProperty("placeholder", True)
        self.label_committed_icon = QLabel(alignment=Qt.AlignCenter)
        folder_icon = QPixmap(":/icons/folder.png")
        folder_icon = folder_icon.scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.label_committed_icon.setPixmap(folder_icon)
        ph_layout.addWidget(self.label_committed_text)
        ph_layout.addWidget(self.label_committed_icon)
        self.placeholder_committed.setMinimumWidth(350)
        self.label_committed = ScaledLabel(alignment=Qt.AlignCenter)
        self.label_committed.setMinimumWidth(350)
        self.label_committed.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self._committed_stack = QStackedLayout()
        self._committed_stack.addWidget(self.placeholder_committed)
        self._committed_stack.addWidget(self.label_committed)
        groupbox_committed_layout.addLayout(self._committed_stack)
        self.image_row.addWidget(self.groupbox_committed, 1)

        # Preview image group
        self.groupbox_preview = QGroupBox("Preview")
        self.groupbox_preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        groupbox_preview_layout = QVBoxLayout(self.groupbox_preview)
        self.label_preview = ScaledLabel("No preview.", alignment=Qt.AlignCenter)
        self.label_preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        groupbox_preview_layout.addWidget(self.label_preview)
        self.label_preview.setMinimumSize(350, 300)
        groupbox_preview_layout.setStretch(0, 1)
        self.image_row.addWidget(self.groupbox_preview, 1)
        center_panel.addLayout(self.image_row)
        center_panel.addStretch()

        # -------- Right: History --------
        right_panel = QVBoxLayout()
        self.groupbox_history = QGroupBox("History")
        self.groupbox_history.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        groupbox_history_layout = QVBoxLayout(self.groupbox_history)
        self.history_list = QListWidget()
        self.history_list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.history_list.setMinimumSize(300, 300)
        groupbox_history_layout.addWidget(self.history_list)
        groupbox_history_layout.addStretch()
        right_panel.addWidget(self.groupbox_history)
        right_panel.addStretch()

        # -------- Layout assembly --------
        main_layout.addLayout(left_panel, 0)
        main_layout.addLayout(center_panel, 1)
        main_layout.addLayout(right_panel, 0)

        # -------- Signal connections (Observer pattern) --------
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        self.add_to_queue_btn.clicked.connect(self.add_filter_to_queue)
        self.apply_filters_btn.clicked.connect(self.apply_queue)
        self.save_image_btn.clicked.connect(self.save_image)
        self.load_image_btn.clicked.connect(self.open_image)
        self.undo_button.clicked.connect(self.undo)
        self.redo_button.clicked.connect(self.redo)
        self.queue_list.itemClicked.connect(self.on_queue_item_clicked)

    def _apply_global_styles(self):
        """
        Apply the application's global stylesheet (Facade).
        """
        self.setStyleSheet("""
        /* ——————————————————————————————————————————————————————————
           GLOBAL PALETTE
           —————————————————————————————————————————————————————————— */
        QWidget {
            background: #F7F7F7;
            color: #000;
            font-family: 'Inter';
        }

        /* ——————————————————————————————————————————————————————————
           WINDOW TITLE (“RasTry”)  
           —————————————————————————————————————————————————————————— */
        QLabel#logo {
            font-family: 'Knewave';
            font-size: 54px;
            color: #9747FF;
        }

        /* ——————————————————————————————————————————————————————————
           GROUPBOXES
           —————————————————————————————————————————————————————————— */
        QGroupBox {
            border: 2px solid #9747FF;
            border-radius: 8px;
            margin-top: 16px;
            padding: 8px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top center;
            padding: 0 8px;
            font-size: 20px;
        }
        QGroupBox#filterQueueBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            padding: 0 8px;
        }

        /* ——————————————————————————————————————————————————————————
           COMBOBOXES
           —————————————————————————————————————————————————————————— */
        QComboBox {
            border: 1px solid #9747FF;
            border-radius: 6px;
            padding: 4px 8px;
            font-size: 20px;
        }
        QComboBox QAbstractItemView {
            selection-background-color: #9747FF;
        }

        /* ——————————————————————————————————————————————————————————
           SLIDERS & CHECKBOXES
           —————————————————————————————————————————————————————————— */
        QSlider::groove:horizontal {
            height: 6px;
            background: #DDD;
            border-radius: 3px;
        }
        QSlider::handle:horizontal {
            width: 14px;
            background: #9747FF;
            margin: -4px 0;
            border-radius: 7px;
        }
        QCheckBox {
            spacing: 8px;
            font-size: 18px;
        }
        QCheckBox::indicator {
            width: 20px; height: 20px;
            border: 2px solid #9747FF;
            border-radius: 4px;
        }
        QCheckBox::indicator:checked {
            background: #9747FF;
        }

        /* ——————————————————————————————————————————————————————————
           RADIOBUTTON GRID  
           —————————————————————————————————————————————————————————— */
        QRadioButton {
            spacing: 6px;
            font-size: 18px;
        }
        QRadioButton::indicator {
            width: 18px; height: 18px;
            border: 2px solid #9747FF;
            border-radius: 5px;
        }
        QRadioButton::indicator:checked {
            background: #9747FF;
        }

        /* ——————————————————————————————————————————————————————————
           BUTTONS  
           —————————————————————————————————————————————————————————— */
        QPushButton {
            border: none;
            border-radius: 12px;
            padding: 8px 16px;
            font-size: 18px;
            background: #9747FF;
            color: white;
        }
        QPushButton:hover {
            background: #B175FF;
        }
        QPushButton:pressed {
            background: #5808C0;
        }

        /* specific overrides */
        QPushButton#btnApply {
            background: #085C0A;
        }
        QPushButton#btnApply:hover{
            background: #0A830D;
        }
        QPushButton#btnApply:pressed {
            background: #064909;
        }

        QPushButton#btnSave,
        QPushButton#btnLoad {
            background: #5808C0;
        }
        QPushButton#btnSave:hover,
        QPushButton#btnLoad:hover {
            background: #7A1ED1;
        }
        QPushButton#btnSave:pressed,
        QPushButton#btnLoad:pressed {
            background: #46059A;
        }

        QPushButton#btnSavePreset,
        QPushButton#btnLoadPreset {
          background: #0066CC;
          color: white;
        }
        QPushButton#btnSavePreset:hover,
        QPushButton#btnLoadPreset:hover {
            background: #3385FF;
        }
        QPushButton#btnSavePreset:pressed,
        QPushButton#btnLoadPreset:pressed {
            background: #004C99;
        }

        QPushButton#btnUndo,
        QPushButton#btnRedo {
            background: #C0750A;
        }
        QPushButton#btnUndo:hover,
        QPushButton#btnRedo:hover {
            background: #D88F30;
        }
        QPushButton#btnUndo:pressed,
        QPushButton#btnRedo:pressed {
            background: #A15A08;
        }

        /* ——————————————————————————————————————————————————————————
           PLACEHOLDER LABEL  
           —————————————————————————————————————————————————————————— */
        QLabel[placeholder="true"] {
            font-size: 24px;
            color: #C4C2C2;
        }

        /* ——————————————————————————————————————————————————————————
           LIST ITEMS (filter queue & history): shrink fonts  
           —————————————————————————————————————————————————————————— */
        QListWidget {
            font-size: 16px;
            border: none;
            background: transparent;
        }
        QListWidget::item {
            padding: 4px 8px;
        }
        QListWidget::item:hover {
            background: rgba(151, 71, 255, 0.1);
        }
        QListWidget::item:selected {
            background: rgba(151, 71, 255, 0.5);
            color: #FFF;
        }
        /* ——————————————————————————————————————————————————————————
           PARAMETER PANEL: labels & editors
           —————————————————————————————————————————————————————————— */
        QWidget#paramPanel QLabel,
        QWidget#paramPanel QSpinBox,
        QWidget#paramPanel QDoubleSpinBox,
        QWidget#paramPanel QLineEdit,
        QWidget#paramPanel QCheckBox{
            font-size: 18px;
        }

        QLabel#queueLabel {
            background: transparent;
        }

        /* ——————————————————————————————————————————————————————————
           DISABLED STATE
           —————————————————————————————————————————————————————————— */
        QPushButton:disabled {
            background: #EEE;
            color: #C4C2C2;
        }

        QPushButton#btnApply:disabled {
            background: #EEE;
            color: #C4C2C2;
        }

        QPushButton#btnSave:disabled,
        QPushButton#btnLoad:disabled {
            background: #EEE;
            color: #C4C2C2;
        }

        QPushButton#btnSavePreset:disabled,
        QPushButton#btnLoadPreset:disabled {
            background: #EEE;
            color: #C4C2C2;
        }

        QPushButton#btnUndo:disabled,
        QPushButton#btnRedo:disabled {
            background: #EEE;
            color: #C4C2C2;
        }

        QComboBox:disabled {
            border-color: #EEE;
            color: #C4C2C2;
        }

        QGroupBox:disabled {
            border-color: #EEE;
        }

        /* any text-bearing widget that can be disabled */
        QLabel:disabled,
        QSpinBox:disabled,
        QDoubleSpinBox:disabled,
        QLineEdit:disabled,
        QCheckBox:disabled,
        QRadioButton:disabled {
            color: #C4C2C2;
        }
        /* ——————————————————————————————————————————————————————————
           SCROLLBAR STYLE
           —————————————————————————————————————————————————————————— */
        QScrollBar:vertical, QScrollBar:horizontal {
            background: transparent;
            border: none;
            margin: 0px;
            width: 16px;   /* For vertical */
            height: 16px;  /* For horizontal */
        }

        QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
            background: #9747FF;
            min-height: 40px;   /* min-width for horizontal */
            border-radius: 8px;
        }

        QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover {
            background: #B175FF;
        }

        QScrollBar::handle:vertical:pressed, QScrollBar::handle:horizontal:pressed {
            background: #5808C0;
        }

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            background: none;
            border: none;
            width: 0px;
            height: 0px;
        }

        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical,
        QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
            background: none;
        }
        /* ——————————————————————————————————————————————————————————
           COMBOBOX TRIANGLE 
           —————————————————————————————————————————————————————————— */
        QComboBox::down-arrow {
          image: url(:/icons/arrow-down.png);
          width: 12px;
          height: 12px;
        }
        QComboBox::down-arrow:disabled {
          image: url(:/icons/arrow-down-black.png);
          width: 12px;
          height: 12px;
        }
        /* ——————————————————————————————————————————————————————————
           SPINBOX UP/DOWN ARROWS  
           —————————————————————————————————————————————————————————— */
        /* 1) Base look for both QSpinBox & QDoubleSpinBox */
        QSpinBox, QDoubleSpinBox {
            background: #fff;
            border: 1px solid #9747FF;
            border-radius: 6px;
            padding: 2px 4px;    /* room for the text */
            min-width: 80px;
            min-height: 28px;
            font-size: 18px;
        }

        /* 2) Hide only the inner frame */
        QSpinBox::frame,
        QDoubleSpinBox::frame {
            border: none;
            background: transparent;
        }

        /* 3) Explicitly redeclare *both* up & down buttons */
        QSpinBox::up-button,
        QDoubleSpinBox::up-button {
            subcontrol-origin: border;
            subcontrol-position: top right;
            width: 20px;
        }
        QSpinBox::down-button,
        QDoubleSpinBox::down-button {
            subcontrol-origin: border;
            subcontrol-position: bottom right;
            width: 20px;
        }

        /* 4) Swap in *your* arrow PNGs */
        QSpinBox::up-arrow,
        QDoubleSpinBox::up-arrow {
            image: url(:/icons/arrow-up.png);
            width: 12px; height: 12px;
        }
        QSpinBox::down-arrow,
        QDoubleSpinBox::down-arrow {
            image: url(:/icons/arrow-down.png);
            width: 12px; height: 12px;
        }



        """)

    # ---------------------- Filter List/Parameter Handling ------------------------

    def _update_filter_list(self):
        """
        Populate the filter selection combo box from the FilterFactory registry.
        """
        self.filter_combo.clear()
        self.filter_combo.addItem("Select a filter")
        for filter_name in FilterFactory._registry:
            self.filter_combo.addItem(filter_name)

    def on_filter_changed(self, filter_name):
        """
        When the filter changes, update the parameter UI accordingly.
        """
        if filter_name == "Select a filter" or not filter_name:
            self.param_panel.setVisible(False)
            self.add_to_queue_btn.setEnabled(False)
            self.param_widgets = {}
            self._do_update_preview()
            return

        self.param_panel.setVisible(True)
        while self.param_layout.count():
            item = self.param_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
        self.param_widgets.clear()

        filter_instance = FilterFactory.create_filter(filter_name)
        schema = filter_instance.get_params_schema()
        for param in schema:
            name = param['name']
            label = param.get('label', name.capitalize())
            ptype = param['type']
            default = param.get('default', 0)
            if ptype == 'enum':
                container = QWidget()
                grid = QGridLayout(container)
                grid.setContentsMargins(0, 0, 0, 0)
                grid.setHorizontalSpacing(8)
                grid.setVerticalSpacing(4)
                btn_group = QButtonGroup(container)
                choices = param["choices"]
                cols = 3
                for idx, (value, text) in enumerate(choices):
                    rb = QRadioButton(text)
                    btn_group.addButton(rb, value)
                    row, col = divmod(idx, cols)
                    grid.addWidget(rb, row, col)
                    if value == default:
                        rb.setChecked(True)
                btn_group.idClicked.connect(lambda _value: self.debounced_update_preview(True))
                self.param_widgets[name] = btn_group
                self.param_layout.addRow(label + ":", container)
                continue
            elif ptype == 'int':
                w = QSpinBox()
                w.setRange(param.get('min', -9999), param.get('max', 9999))
                w.setValue(default)
                w.setSingleStep(param.get('step', 1))
                w.valueChanged.connect(partial(self.debounced_update_preview, True))
            elif ptype == 'float':
                w = QDoubleSpinBox()
                w.setRange(param.get('min', -9999.0), param.get('max', 9999.0))
                w.setValue(default)
                w.setSingleStep(param.get('step', 0.1))
                w.valueChanged.connect(partial(self.debounced_update_preview, True))
            elif ptype == 'str':
                w = QLineEdit()
                w.setText(str(default))
                w.textChanged.connect(partial(self.debounced_update_preview, True))
            elif ptype == 'bool':
                w = QCheckBox()
                w.setChecked(bool(default))
                w.stateChanged.connect(partial(self.debounced_update_preview, True))
            else:
                continue
            self.param_widgets[name] = w
            self.param_layout.addRow(label + ":", w)
        self.add_to_queue_btn.setEnabled(True)
        self.debounced_update_preview(candidate=True)
        self._update_filter_add_enabled()

    def get_filter_params(self):
        """
        Collect current filter parameter values from the UI.

        Returns:
            dict: Parameter names and values.
        """
        params = {}
        for name, widget in self.param_widgets.items():
            if isinstance(widget, QSpinBox) or isinstance(widget, QDoubleSpinBox):
                params[name] = widget.value()
            elif isinstance(widget, QLineEdit):
                params[name] = widget.text()
            elif isinstance(widget, QCheckBox):
                params[name] = widget.isChecked()
            elif isinstance(widget, QButtonGroup):
                params[name] = widget.checkedId()
        return params

    # ---------------------- Filter Queue/Composite Handling -----------------------

    def add_filter_to_queue(self):
        """
        Add the selected filter (with params) to the queue (Composite pattern).
        """
        filter_name = self.filter_combo.currentText()
        if not filter_name or filter_name == "Select a filter":
            return
        params = self.get_filter_params()
        repeat_number = self._filter_name_next_number.get(filter_name, 1)
        self._filter_name_next_number[filter_name] = repeat_number + 1
        preset = FilterPreset(filter_name, params)
        self.filter_queue.append((preset, repeat_number, True))
        self.update_queue_display()
        self.filter_combo.setCurrentIndex(0)
        self.param_panel.setVisible(False)
        self.add_to_queue_btn.setEnabled(False)
        self.debounced_update_preview(candidate=False)
        self.apply_filters_btn.setEnabled(True)

    def update_queue_display(self):
        """
        Update the UI to reflect the current filter queue (Composite pattern).
        """
        self.queue_list.clear()
        for i, (preset, repeat_number, visible) in enumerate(self.filter_queue):
            fname = preset.filter_name
            show_num = repeat_number > 1
            item = QListWidgetItem()
            item.setFlags(Qt.ItemIsSelectable | Qt.ItemIsEnabled)
            item.setData(Qt.UserRole, (fname, repeat_number))
            self.queue_list.addItem(item)
            self._add_queue_item_buttons(i, i + 1, fname, show_num, repeat_number, visible)
        self.apply_filters_btn.setEnabled(len(self.filter_queue) > 0)
        self.save_image_btn.setEnabled(self.image_doc.get_image() is not None)
        self.update_preset_buttons()
        self.debounced_update_preview(candidate=False)

    def _add_queue_item_buttons(self, idx, order, fname, show_num, repeat_number, visible):
        """
        Add queue item widget with control buttons.
        """
        row_widget = QWidget()
        row_widget.setAutoFillBackground(False)
        row_widget.setAttribute(Qt.WA_TranslucentBackground, True)
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(2, 6, 2, 12)
        row_layout.setSpacing(6)
        row_layout.setAlignment(Qt.AlignVCenter)

        label_txt = f"{order}. {fname}"
        if show_num:
            label_txt += f" ({repeat_number})"
        eye_btn = QPushButton()
        eye_btn.setFlat(True)
        eye_btn.setFixedSize(24, 24)
        eye_btn.setIcon(QIcon(":/icons/visible.png" if visible else ":/icons/hidden.png"))
        eye_btn.clicked.connect(lambda _, i=idx: self.toggle_filter_visibility(i))
        row_layout.addWidget(eye_btn)

        label = QLabel(label_txt)
        label.setEnabled(visible)
        label.setObjectName("queueLabel")
        row_layout.addWidget(label)
        row_layout.addStretch()

        up_btn = QPushButton("")
        down_btn = QPushButton("")
        rm_btn = QPushButton("")
        up_btn.setIcon(QIcon(":/icons/up-arrow.png"))
        down_btn.setIcon(QIcon(":/icons/down-arrow.png"))
        rm_btn.setIcon(QIcon(":/icons/remove.png"))
        rm_btn.setIconSize(QSize(20, 20))
        for btn in (up_btn, down_btn, rm_btn):
            btn.setFixedSize(26, 26)
            btn.setFocusPolicy(Qt.NoFocus)
        up_btn.clicked.connect(lambda _, i=idx: self.on_up_clicked(i))
        down_btn.clicked.connect(lambda _, i=idx: self.on_down_clicked(i))
        rm_btn.clicked.connect(lambda _, i=idx: self.remove_queue_item(i))
        if idx == 0:
            up_btn.setEnabled(False)
        if idx == len(self.filter_queue) - 1:
            down_btn.setEnabled(False)
        row_layout.addWidget(up_btn)
        row_layout.addWidget(down_btn)
        row_layout.addWidget(rm_btn)

        row_widget.setMinimumHeight(42)
        item = self.queue_list.item(idx)
        item.setSizeHint(row_widget.sizeHint())
        self.queue_list.setItemWidget(item, row_widget)

    def on_up_clicked(self, idx):
        """Move a filter up in the queue."""
        if idx > 0:
            self.move_queue_item(idx, idx - 1)
            self.queue_list.setCurrentRow(idx - 1)

    def on_down_clicked(self, idx):
        """Move a filter down in the queue."""
        if idx < len(self.filter_queue) - 1:
            self.move_queue_item(idx, idx + 1)
            self.queue_list.setCurrentRow(idx + 1)

    def toggle_filter_visibility(self, index: int):
        """Flip visible flag for the filter at `index`."""
        p, n, vis = self.filter_queue[index]
        self.filter_queue[index] = (p, n, not vis)
        self.update_queue_display()
        self.debounced_update_preview(candidate=False)

    def on_queue_item_clicked(self, item):
        """Reserved for possible future UI features."""
        pass

    def remove_queue_item(self, index):
        """Remove a filter from the queue."""
        if 0 <= index < len(self.filter_queue):
            self.filter_queue.pop(index)
            self.update_queue_display()

    def move_queue_item(self, from_index, to_index):
        """Move a filter within the queue."""
        if 0 <= from_index < len(self.filter_queue) and 0 <= to_index < len(self.filter_queue):
            self.filter_queue.insert(to_index, self.filter_queue.pop(from_index))
            self.update_queue_display()

    def apply_queue(self):
        """
        Apply all filters in the queue to the image (Command + Composite).
        """
        if not self.filter_queue or self.image_doc.get_image() is None:
            return

        presets = [preset for (preset, _, _) in self.filter_queue]
        stack = FilterStack(presets)
        op_desc = " + ".join(
            f"{p.filter_name}" + (f" ({n})" if n > 1 else "")
            for (p, n, _) in self.filter_queue
        )

        hidden_count = sum(1 for _, _, vis in self.filter_queue if not vis)
        if hidden_count:
            reply = QMessageBox.question(
                self, "Hidden Filters",
                f"{hidden_count} filter(s) are hidden — they will still apply.\n\nProceed?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            if reply != QMessageBox.Yes:
                return

        cmd = CompositeFilterStackCommand(self.image_doc, presets)
        self.history.do(cmd)
        self._committed_image = self.image_doc.get_image().copy()
        if self._current_history_index < len(self.history_display) - 1:
            self.history_display = self.history_display[:self._current_history_index + 1]
        self.history_display.append((stack, op_desc))
        self._current_history_index += 1
        self.filter_queue.clear()
        self._filter_instance_counts = {}
        self._filter_name_next_number = {}
        self.update_queue_display()
        self._display_committed(self._committed_image)
        self.debounced_update_preview()
        self.update_undo_redo_buttons()
        self.update_history_display()

    # ---------------------- File IO & Drag-and-Drop -----------------------

    def eventFilter(self, obj, event):
        """
        Enable click-to-load on original image groupbox.
        """
        if (obj is self.groupbox_committed and event.type() == QEvent.MouseButtonPress and self.image_doc.get_image() is None):
            self.open_image()
            return True
        return super().eventFilter(obj, event)

    def open_image(self):
        """
        Open an image file.
        """
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.gif);;All Files (*)",
            options=options
        )
        if file_name:
            self._load_image(file_name)

    def _load_image(self, file_path):
        """
        Load an image and reset the UI/application state.
        """
        self.image_doc.load_image(file_path)
        img = self.image_doc.get_image()
        self._committed_image = img.copy() if img is not None else None
        self._display_committed(self._committed_image)
        self.debounced_update_preview()
        self._update_filter_add_enabled()
        self.filter_queue.clear()
        self._filter_instance_counts.clear()
        self._filter_name_next_number.clear()
        self.history._undo_stack.clear()
        self.history._redo_stack.clear()
        self.history_display.clear()
        self._current_history_index = -1
        self.update_queue_display()
        self.update_undo_redo_buttons()
        self.update_preset_buttons()
        self.update_history_display()
        self.filter_combo.setCurrentIndex(0)

    def dragEnterEvent(self, event):
        """
        Accept drag events for supported image file types.
        """
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    ext = os.path.splitext(url.toLocalFile())[1].lower()
                    if ext in ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.gif'):
                        event.acceptProposedAction()
                        return
        event.ignore()

    def dropEvent(self, event):
        """
        Handle dropped image files.
        """
        if event.mimeData().hasUrls():
            file_path = event.mimeData().urls()[0].toLocalFile()
            self._load_image(file_path)
            event.acceptProposedAction()
        else:
            event.ignore()

    def _update_filter_add_enabled(self):
        """
        Enable filter queue controls if an image is loaded.
        """
        image_loaded = self.image_doc.get_image() is not None
        valid_filter = self.filter_combo.currentText() != "Select a filter"
        self.add_to_queue_btn.setEnabled(image_loaded and valid_filter)
        self.param_panel.setVisible(image_loaded and valid_filter)
        self.filter_combo.setEnabled(image_loaded)

    def update_preset_buttons(self):
        """Enable/disable save/load preset buttons according to app state."""
        # Save is only enabled if there is something to save
        self.save_preset_btn.setEnabled(len(self.filter_queue) > 0)
        # Load is only enabled if an image is loaded
        self.load_preset_btn.setEnabled(self.image_doc.get_image() is not None)

    def save_image(self):
        """
        Save the current image to disk.
        """
        if self.image_doc.get_image() is None:
            QMessageBox.warning(self, "Warning", "No image to save!")
            return
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Save Image", "",
            "PNG (*.png);;JPEG (*.jpg *.jpeg);;BMP (*.bmp);;TIFF (*.tiff *.tif);;GIF (*.gif)",
            options=options
        )
        if file_name:
            self.image_doc.save_image(file_name)
            QMessageBox.information(self, "Image Saved", "Image saved successfully.")

    def save_filter_queue(self):
        """
        Save the filter queue (Composite) to a preset file.
        """
        if not self.filter_queue:
            QMessageBox.information(self, "Save Filter Queue", "Filter queue is empty.")
            return
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Filter Queue", "", "JSON (*.json)", options=options)
        if file_name:
            stack = FilterStack([item[0] for item in self.filter_queue])
            SettingsManager().save_filter_stack(file_name, stack)
            QMessageBox.information(self, "Filter Queue Saved", "Filter queue saved successfully.")

    def load_filter_queue(self):
        """
        Load a filter queue (Composite) from a preset file.
        """
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(self, "Load Filter Queue", "", "JSON (*.json)", options=options)
        if file_name:
            stack = SettingsManager().load_filter_stack(file_name)
            self.filter_queue.clear()
            self._filter_instance_counts = {}
            self._filter_name_next_number = {}
            for preset in stack.presets:
                fname = preset.filter_name
                repeat_number = self._filter_name_next_number.get(fname, 1)
                self._filter_name_next_number[fname] = repeat_number + 1
                used_numbers = self._filter_instance_counts.get(fname, set())
                used_numbers.add(repeat_number)
                self._filter_instance_counts[fname] = used_numbers
                self.filter_queue.append((preset, repeat_number, True))
            self.update_queue_display()
            self.debounced_update_preview(candidate=False)
            self.apply_filters_btn.setEnabled(True)

    # -------------------------- Undo/Redo & History --------------------------

    def undo(self):
        """Undo last filter application (Command/Memento)."""
        if not self.history.can_undo():
            return
        self.history.undo()
        self._committed_image = (self.image_doc.get_image().copy()
                                 if self.image_doc.get_image() is not None else None)
        self._current_history_index = max(-1, self._current_history_index - 1)
        self._display_committed(self._committed_image)
        self.debounced_update_preview()
        self.update_undo_redo_buttons()
        self.update_history_display()

    def redo(self):
        """Redo last undone operation (Command/Memento)."""
        if not self.history.can_redo():
            return
        self.history.redo()
        self._committed_image = (self.image_doc.get_image().copy()
                                 if self.image_doc.get_image() is not None else None)
        if self._current_history_index < len(self.history_display) - 1:
            self._current_history_index += 1
        self._display_committed(self._committed_image)
        self.debounced_update_preview()
        self.update_undo_redo_buttons()
        self.update_history_display()

    def update_undo_redo_buttons(self):
        """Update enable/disable state for undo/redo buttons."""
        self.undo_button.setEnabled(self.history.can_undo())
        self.redo_button.setEnabled(self.history.can_redo())

    def update_history_display(self):
        """Update the visible history list."""
        self.history_list.clear()
        for idx, (stack, op_desc) in enumerate(self.history_display):
            if idx > self._current_history_index:
                break
            text = f"{idx + 1}. {op_desc}"
            item = QListWidgetItem(text)
            self.history_list.addItem(item)

    # ------------------------- Preview & Image Display -----------------------

    def debounced_update_preview(self, candidate=False):
        """Update the preview after a short debounce (UI responsiveness)."""
        self._preview_candidate = candidate
        self.preview_timer.start(150)

    def _do_update_preview(self):
        """Internal: update the preview label after filter changes."""
        if self._committed_image is None:
            self._display_preview(None)
            return
        img = self._committed_image.copy()
        for preset, _, visible in self.filter_queue:
            if not visible:
                continue
            filter_instance = FilterFactory.create_filter(preset.filter_name)
            img = filter_instance.apply(img, **preset.params)
        if getattr(self, '_preview_candidate', False):
            filter_name = self.filter_combo.currentText()
            if filter_name != "Select a filter" and filter_name:
                params = self.get_filter_params()
                filter_instance = FilterFactory.create_filter(filter_name)
                img = filter_instance.apply(img, **params)
        self._display_preview(img)

    def _display_committed(self, img: np.ndarray):
        """Show the committed/original image in the left panel."""
        if img is None:
            self._committed_stack.setCurrentIndex(0)
            return
        self._committed_stack.setCurrentIndex(1)
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_img.shape
        bytes_per_line = ch * w
        qt_img = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_img)
        self.label_committed.setPixmap(pixmap)
        self.label_committed.setText("")

    def _display_preview(self, img: np.ndarray):
        """Show the preview image (after queued filters) in the right panel."""
        if img is None:
            self.label_preview.setText("No preview.")
            self.label_preview.setPixmap(QPixmap())
            return
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_img.shape
        bytes_per_line = ch * w
        qt_img = QImage(rgb_img.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_img)
        self.label_preview.setPixmap(pixmap)
        self.label_preview.setText("")
