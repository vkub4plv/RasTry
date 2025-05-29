from PyQt5.QtWidgets import (
    QMainWindow, QAction, QFileDialog, QLabel, QVBoxLayout, QWidget,
    QPushButton, QHBoxLayout, QComboBox, QMessageBox,
    QFormLayout, QSpinBox, QDoubleSpinBox, QLineEdit, QCheckBox,
    QGroupBox, QListWidget, QListWidgetItem, QAbstractItemView,
    QFrame, QListView, QStyle, QSizePolicy, QStackedLayout,
    QButtonGroup, QRadioButton, QGridLayout
)
from PyQt5.QtGui import QPixmap, QImage, QIcon
from PyQt5.QtCore import Qt, QTimer, QSize, QEvent

import numpy as np
import cv2

from gui.widgets import ScaledLabel

from core.image_document import ImageDocument
from core.filter_base import FilterFactory
from core.history_manager import HistoryManager
from core.command import CompositeFilterStackCommand
from myio.settings_manager import SettingsManager
from core.filter_preset import FilterPreset, FilterStack

import os
from functools import partial

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RasTry")

        # Allow drag‐and‐drop of image files onto the window
        self.setAcceptDrops(True)

        self.image_doc = ImageDocument()
        self.history = HistoryManager()
        self._committed_image = None  # Left image

        self.filter_queue = []  # List of (FilterPreset, repeat_number, visible)
        self._filter_instance_counts = {}
        self._filter_name_next_number = {}

        self.history_display = []  # Each entry: (FilterStack, description string)
        self._current_history_index = -1

        self.preview_timer = QTimer(self)
        self.preview_timer.setSingleShot(True)
        self.preview_timer.timeout.connect(self._do_update_preview)

        self._setup_ui()
        self.resize(1200, 700)
        self._update_filter_list()
        self.update_undo_redo_buttons()
        self._update_filter_add_enabled()

        self.groupbox_committed.installEventFilter(self)

    def _setup_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        main_layout = QHBoxLayout(self.central_widget)

        # -- Left panel: filter select, params, queue, buttons
        left_panel = QVBoxLayout()

        # Filter selection
        self.filter_combo = QComboBox()
        self.filter_combo.addItem("Select a filter")
        left_panel.addWidget(self.filter_combo)

        # Dynamic parameter panel
        self.param_panel = QWidget()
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

        # Filter queue label
        queue_label = QLabel("Filter queue:")
        queue_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        left_panel.addWidget(queue_label)

        # Filter queue widget (QListWidget)
        self.queue_list = QListWidget()
        self.queue_list.setSelectionMode(QAbstractItemView.NoSelection)
        self.queue_list.setDragDropMode(QAbstractItemView.InternalMove)
        self.queue_list.setDefaultDropAction(Qt.MoveAction)
        self.queue_list.setMinimumWidth(400)
        left_panel.addWidget(self.queue_list)

        # Apply and save buttons
        self.apply_filters_btn = QPushButton("Apply filters")
        self.apply_filters_btn.setEnabled(False)
        left_panel.addWidget(self.apply_filters_btn)
        self.save_image_btn = QPushButton("Save image")
        self.save_image_btn.setEnabled(False)
        left_panel.addWidget(self.save_image_btn)

        # Undo/Redo buttons
        self.undo_button = QPushButton("Undo")
        self.redo_button = QPushButton("Redo")
        undo_redo_row = QHBoxLayout()
        undo_redo_row.addWidget(self.undo_button)
        undo_redo_row.addWidget(self.redo_button)
        left_panel.addLayout(undo_redo_row)

        left_panel.addStretch()

        # -- Center: Before/After
        center_panel = QVBoxLayout()
        self.image_row = QHBoxLayout()
        self.groupbox_committed = QGroupBox("Original")
        self.groupbox_committed.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding
        )
        groupbox_committed_layout = QVBoxLayout(self.groupbox_committed)
        # Placeholder shown when no image is loaded
        self.placeholder_committed = QWidget()
        self.placeholder_committed.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        ph_layout = QVBoxLayout(self.placeholder_committed)
        ph_layout.setContentsMargins(0, 0, 0, 0)
        ph_layout.setSpacing(5)
        ph_layout.setAlignment(Qt.AlignCenter)
        self.label_committed_text = QLabel("Select a file or drag and drop", alignment=Qt.AlignCenter)
        self.label_committed_icon = QLabel(alignment=Qt.AlignCenter)
        folder_icon = self.style().standardIcon(QStyle.SP_DirOpenIcon)
        self.label_committed_icon.setPixmap(folder_icon.pixmap(QSize(64, 64)))
        ph_layout.addWidget(self.label_committed_text)
        ph_layout.addWidget(self.label_committed_icon)
        self.placeholder_committed.setMinimumWidth(300)

        self.label_committed = ScaledLabel(alignment=Qt.AlignCenter)
        self.label_committed.setMinimumWidth(300)
        self.label_committed.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding
        )
        self._committed_stack = QStackedLayout()
        self._committed_stack.addWidget(self.placeholder_committed)
        self._committed_stack.addWidget(self.label_committed)
        groupbox_committed_layout.addLayout(self._committed_stack)
        self.image_row.addWidget(self.groupbox_committed, 1)

        self.groupbox_preview = QGroupBox("Preview (All Filters Applied)")
        self.groupbox_preview.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding
        )
        groupbox_preview_layout = QVBoxLayout(self.groupbox_preview)
        self.label_preview = ScaledLabel("No preview.", alignment=Qt.AlignCenter)
        self.label_preview.setSizePolicy(
            QSizePolicy.Expanding, QSizePolicy.Expanding
        )
        groupbox_preview_layout.addWidget(self.label_preview)
        self.label_preview.setMinimumSize(300, 300)
        groupbox_preview_layout.setStretch(0, 1)
        self.image_row.addWidget(self.groupbox_preview, 1)
        center_panel.addLayout(self.image_row)
        center_panel.addStretch()

        # -- Right panel: History
        right_panel = QVBoxLayout()
        history_label = QLabel("History")
        history_label.setStyleSheet("font-weight: bold;")
        right_panel.addWidget(history_label)
        self.history_list = QListWidget()
        self.history_list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.history_list.setMinimumWidth(300)
        right_panel.addWidget(self.history_list)
        right_panel.addStretch()

        # -- Assemble main layout
        main_layout.addLayout(left_panel, 0)
        main_layout.addLayout(center_panel, 1)
        main_layout.addLayout(right_panel, 0)

        # -- Menu bar for file actions
        open_action = QAction("Open Image", self)
        open_action.triggered.connect(self.open_image)
        save_queue_action = QAction("Save Filter Queue...", self)
        save_queue_action.triggered.connect(self.save_filter_queue)
        load_queue_action = QAction("Load Filter Queue...", self)
        load_queue_action.triggered.connect(self.load_filter_queue)

        menubar = self.menuBar()
        file_menu = menubar.addMenu("&File")
        file_menu.addAction(open_action)
        file_menu.addSeparator()
        file_menu.addAction(save_queue_action)
        file_menu.addAction(load_queue_action)

        # -- Connect signals
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        self.add_to_queue_btn.clicked.connect(self.add_filter_to_queue)
        self.apply_filters_btn.clicked.connect(self.apply_queue)
        self.save_image_btn.clicked.connect(self.save_image)
        self.undo_button.clicked.connect(self.undo)
        self.redo_button.clicked.connect(self.redo)
        self.queue_list.itemClicked.connect(self.on_queue_item_clicked)

    def eventFilter(self, obj, event):
        if (obj is self.groupbox_committed
            and event.type() == QEvent.MouseButtonPress
            and self.image_doc.get_image() is None):
            self.open_image()
            return True
        return super().eventFilter(obj, event)

    def _update_filter_list(self):
        self.filter_combo.clear()
        self.filter_combo.addItem("Select a filter")
        for filter_name in FilterFactory._registry:
            self.filter_combo.addItem(filter_name)

    def on_filter_changed(self, filter_name):
        # Show params only for real filters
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
                cols = 4 # ← number of buttons per row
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
                w.valueChanged.connect(partial(self.debounced_update_preview, True))
            elif ptype == 'bool':
                w = QCheckBox()
                w.setChecked(bool(default))
                w.valueChanged.connect(partial(self.debounced_update_preview, True))
            else:
                continue
            self.param_widgets[name] = w
            self.param_layout.addRow(label + ":", w)
        self.add_to_queue_btn.setEnabled(True)
        self.debounced_update_preview(candidate=True)
        self._update_filter_add_enabled()

    def get_filter_params(self):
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

    def add_filter_to_queue(self):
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
        self.queue_list.clear()
        for i, (preset, repeat_number, visible) in enumerate(self.filter_queue):
            fname = preset.filter_name
            show_num = repeat_number > 1
            item = QListWidgetItem()
            item.setFlags(Qt.ItemIsEnabled)
            item.setData(Qt.UserRole, (fname, repeat_number))
            self.queue_list.addItem(item)
            self._add_queue_item_buttons(i, i + 1, fname, show_num, repeat_number, visible)
        self.apply_filters_btn.setEnabled(len(self.filter_queue) > 0)
        self.save_image_btn.setEnabled(self.image_doc.get_image() is not None)
        self.debounced_update_preview(candidate=False)

    def _add_queue_item_buttons(self, idx, order, fname, show_num, repeat_number, visible):
        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(2, 2, 2, 2)
        row_layout.setSpacing(4)
        row_layout.setAlignment(Qt.AlignVCenter)

        label_txt = f"{order}. {fname}"
        if show_num:
            label_txt += f" ({repeat_number})"
        eye_btn = QPushButton()
        eye_btn.setFlat(True)
        eye_btn.setFixedSize(24, 24)
        eye_btn.setIcon(QIcon(os.path.join('icons', visible and 'visible.png' or 'hidden.png')))
        eye_btn.clicked.connect(lambda _, i=idx: self.toggle_filter_visibility(i))
        row_layout.addWidget(eye_btn)

        label = QLabel(label_txt)
        label.setEnabled(visible)
        row_layout.addWidget(label)

        row_layout.addStretch()

        up_btn = QPushButton("↑")
        down_btn = QPushButton("↓")
        rm_btn = QPushButton("🗑️")
        for btn in (up_btn, down_btn, rm_btn):
            btn.setFixedSize(26, 26)
            btn.setFocusPolicy(Qt.NoFocus)
        up_btn.clicked.connect(lambda _, i=idx: self.move_queue_item(i, i - 1))
        down_btn.clicked.connect(lambda _, i=idx: self.move_queue_item(i, i + 1))
        rm_btn.clicked.connect(lambda _, i=idx: self.remove_queue_item(i))
        if idx == 0:
            up_btn.setEnabled(False)
        if idx == len(self.filter_queue) - 1:
            down_btn.setEnabled(False)
        row_layout.addWidget(up_btn)
        row_layout.addWidget(down_btn)
        row_layout.addWidget(rm_btn)

        item = self.queue_list.item(idx)
        item.setSizeHint(row_widget.sizeHint())
        self.queue_list.setItemWidget(item, row_widget)

    def toggle_filter_visibility(self, index: int):
        """Flip visible flag for the filter at `index`."""
        p, n, vis = self.filter_queue[index]
        self.filter_queue[index] = (p, n, not vis)
        self.update_queue_display()
        self.debounced_update_preview(candidate=False)

    def on_queue_item_clicked(self, item):
        # Could be used in the future
        pass

    def remove_queue_item(self, index):
        if 0 <= index < len(self.filter_queue):
            self.filter_queue.pop(index)
            self.update_queue_display()

    def move_queue_item(self, from_index, to_index):
        if 0 <= from_index < len(self.filter_queue) and 0 <= to_index < len(self.filter_queue):
            self.filter_queue.insert(to_index, self.filter_queue.pop(from_index))
            self.update_queue_display()

    def apply_queue(self):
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

    def open_image(self):
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Open Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.gif);;All Files (*)",
            options=options
        )
        if file_name:
            self._load_image(file_name)

    def _load_image(self, file_path):
        """Common logic after selecting or dropping a file."""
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
        self.update_history_display()
        self.filter_combo.setCurrentIndex(0)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                if url.isLocalFile():
                    ext = os.path.splitext(url.toLocalFile())[1].lower()
                    if ext in ('.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.gif'):
                        event.acceptProposedAction()
                        return
        event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            file_path = event.mimeData().urls()[0].toLocalFile()
            self._load_image(file_path)
            event.acceptProposedAction()
        else:
            event.ignore()

    def _update_filter_add_enabled(self):
        image_loaded = self.image_doc.get_image() is not None
        valid_filter = self.filter_combo.currentText() != "Select a filter"
        self.add_to_queue_btn.setEnabled(image_loaded and valid_filter)
        self.param_panel.setVisible(image_loaded and valid_filter)
        self.filter_combo.setEnabled(image_loaded)

    def save_image(self):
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

    def save_filter_queue(self):
        if not self.filter_queue:
            QMessageBox.information(self, "Save Filter Queue", "Filter queue is empty.")
            return
        options = QFileDialog.Options()
        file_name, _ = QFileDialog.getSaveFileName(self, "Save Filter Queue", "", "JSON (*.json)", options=options)
        if file_name:
            stack = FilterStack([preset for (preset, _) in self.filter_queue])
            SettingsManager().save_filter_stack(file_name, stack)
            QMessageBox.information(self, "Filter Queue Saved", "Filter queue saved successfully.")

    def load_filter_queue(self):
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
                self.filter_queue.append((preset, repeat_number))
            self.update_queue_display()
            self.debounced_update_preview(candidate=False)
            self.apply_filters_btn.setEnabled(True)

    def undo(self):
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

    def _display_committed(self, img: np.ndarray):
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

    def debounced_update_preview(self, candidate=False):
        self._preview_candidate = candidate
        self.preview_timer.start(150)

    def _do_update_preview(self):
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

    def update_undo_redo_buttons(self):
        self.undo_button.setEnabled(self.history.can_undo())
        self.redo_button.setEnabled(self.history.can_redo())

    def update_history_display(self):
        self.history_list.clear()
        # Only display history entries up to the current index
        for idx, (stack, op_desc) in enumerate(self.history_display):
            if idx > self._current_history_index:
                break
            text = f"{idx + 1}. {op_desc}"
            item = QListWidgetItem(text)
            self.history_list.addItem(item)
