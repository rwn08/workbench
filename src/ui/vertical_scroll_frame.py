from PySide6.QtCore import Qt
from PySide6.QtWidgets import QScrollArea, QWidget, QVBoxLayout, QCheckBox, QLabel, QFrame


class VerticalScrollFrame(QScrollArea):
    """
    A vertically scrolling container. Add widgets to content_layout (see get_content_frame()).
    """

    def __init__(self, parent=None, **_ignored):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.content_frame = QWidget()
        self.content_layout = QVBoxLayout(self.content_frame)
        self.content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.setWidget(self.content_frame)

    def get_content_frame(self):
        return self.content_frame

    def get_content_frame_children(self):
        return [self.content_layout.itemAt(i).widget() for i in range(self.content_layout.count())]


class ObjectCheckbox(QCheckBox):
    """ A checkbox which carries an arbitrary object. """

    def __init__(self, text="", obj=None, on_toggle=None, parent=None):
        super().__init__(text, parent)
        self.obj = obj
        self.on_toggle = on_toggle
        self.clicked.connect(self._on_toggle)

    def __str__(self):
        return f"Checkbox, obj: {str(self.obj)} - checked {self.isChecked()}"

    def _on_toggle(self):
        if self.on_toggle:
            self.on_toggle(self)

    def check(self):
        self.setChecked(True)

    def uncheck(self):
        self.setChecked(False)


class CheckboxList(VerticalScrollFrame):
    def __init__(self, parent=None, *, on_checkbox_toggle=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.check_boxes = []
        self.on_checkbox_toggle = on_checkbox_toggle

    def add_checkbox(self, text, obj=None, **_options):
        if not text:
            text = str(obj)
        checkbox = ObjectCheckbox(text, obj=obj, on_toggle=self._on_checkbox_toggle)
        self.content_layout.addWidget(checkbox)
        self.check_boxes.append(checkbox)
        return checkbox

    def add_label(self, text, obj=None, **_options):
        if not text:
            text = str(obj)
        label = QLabel(text)
        label.obj = obj
        self.content_layout.addWidget(label)
        return label

    def remove_checkbox(self, checkbox):
        self.check_boxes.remove(checkbox)
        self.content_layout.removeWidget(checkbox)
        checkbox.deleteLater()

    def get_checked_boxes(self):
        return [cb for cb in self.check_boxes if cb.isChecked()]

    def get_checked_objects(self):
        return [cb.obj for cb in self.check_boxes if cb.isChecked()]

    def count_checked(self):
        return len(self.get_checked_boxes())

    def _on_checkbox_toggle(self, checkbox):
        if self.on_checkbox_toggle:
            self.on_checkbox_toggle(checkbox)

    def check_all(self):
        for cb in self.check_boxes:
            cb.setChecked(True)

    def uncheck_all(self):
        for cb in self.check_boxes:
            cb.setChecked(False)
