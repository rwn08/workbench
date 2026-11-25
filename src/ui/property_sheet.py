from enum import Enum

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QGridLayout, QLabel, QLineEdit, QComboBox, QCheckBox, QSpinBox,
                               QPlainTextEdit, QSizePolicy)

import string_utils
from ui.tooltip import Tooltip


class PropertyType(Enum):
    ENTRY = 0
    COMBO = 1
    CHECKBOX = 2
    SPINBOX = 3
    LABEL = 4


class IDescribableProperties:
    """
    An interface for classes to update a descriptor table with PropertyDescriptors appropriate for its attributes.
    """

    @classmethod
    def describe_properties(cls, property_table: "PropertyDescriptorTable"):
        ...


class PropertyDescriptor:
    """
    A descriptor for a specific property sheet attribute.
    """

    def __init__(self, attribute, force_type=None, hidden=False, prompt_text=None,
                 options_generator=None, options_filter=None, style=None, read_only=False, lines=1, tip_text=None,
                 annotation=None, annotation_color=None):
        self.attribute = attribute  # Name of object attribute we're describing
        self.force_type = force_type  # Force the control to be a particular type (e.g. bool). Useful for nullables.
        self.hidden = hidden  # Hide this attribute
        self.read_only = read_only
        self.prompt_text = prompt_text  # Prompt text for the attribute
        self.options_generator = options_generator
        self.options_filter = options_filter
        self.lines = lines
        self.tool_tip_text = tip_text
        self.annotation = annotation
        self.annotation_color = annotation_color

        # If property style is str (uses template) it will be expanded by the PropertyDescriptorTable upon adding.
        if style is None:
            style = PropertyStyle()
        self.style: str | PropertyStyle = style


class PropertyStyle:
    """
    A style for a property sheet entry (could be applied to any attribute)
    """

    def __init__(self, prompt_text_color=None, item_text_color=None):
        self.prompt_text_color = prompt_text_color
        self.item_text_color = item_text_color

    def update_style(self, new_style):
        attributes = ["prompt_text_color", "item_text_color"]
        for a in attributes:
            self.smart_update_attribute(a, new_style)

    def smart_update_attribute(self, attribute, new_style):
        """
        A copy of an attribute from new_style ONLY if the style defines it (non-None).
        @param attribute:
        @param new_style:
        @return:
        """
        if hasattr(new_style, attribute):
            val = getattr(new_style, attribute)
            if val is not None:
                setattr(self, attribute, val)


class PropertyDescriptorTable:
    def __init__(self):
        # dict key cls of dict key attribute of PropertyDescriptor
        self.descriptors = {}
        # dict key style_name of PropertyStyle
        self.style_templates = {}

    def populate_for_class(self, cls):
        cls_dict = self.descriptors.get(cls)
        if cls_dict:
            # Done already
            return
        if issubclass(cls, IDescribableProperties):
            cls.describe_properties(self)

    def expand_style(self, prop: PropertyDescriptor):
        if type(prop.style) is str:
            style_name = prop.style
            style_entry = self.style_templates.get(style_name)
            if style_entry:
                prop.style = PropertyStyle()
                prop.style.update_style(style_entry)
            else:
                print("property style template undefined: " + style_name)

    def add(self, cls, prop_descriptors):
        if type(prop_descriptors) is PropertyDescriptor:
            prop_descriptors = [prop_descriptors]

        cls_dict = self.get_or_create_class_descriptor(cls)

        for prop in prop_descriptors:  # type: PropertyDescriptor
            # add
            key = prop.attribute
            if key:
                self.expand_style(prop)
                cls_dict[key] = prop

    def add_style_template(self, style: str, template: PropertyStyle):
        self.style_templates[style] = template

    def get_or_create_class_descriptor(self, cls):
        cls_dict = self.descriptors.get(cls)
        if cls_dict is None:
            cls_dict = {}
            self.descriptors[cls] = cls_dict
        return cls_dict

    @staticmethod
    def safe_get_descriptor(descriptor: "PropertyDescriptorTable", cls, attribute) -> PropertyDescriptor | None:
        if descriptor:
            return descriptor.get_descriptor(cls, attribute)
        return None

    def get_descriptor(self, cls, attribute) -> PropertyDescriptor | None:
        result = None
        cls_dict = self.descriptors.get(cls)
        if cls_dict:
            result = cls_dict.get(attribute)
        return result

    def update(self, cls, attribute, style):
        cls_dict = self.get_or_create_class_descriptor(cls)
        prop = cls_dict.get(attribute)
        if not prop:
            print("No styling to update - creating: " + str(cls) + ", " + attribute)
            prop = PropertyDescriptor(attribute)
            cls_dict[attribute] = prop
        style_item = self.style_templates.get(style)
        if not style_item:
            print("No defined style: " + style)
            return
        prop.style.update_style(style_item)


class PropertyItem:
    """
    The model for an item in a property sheet.
    """

    def __init__(self, parent: "PropertySheet", name: str, *, value: str = "", int_value: int = 0, on_changed=None,
                 property_type: PropertyType = PropertyType.ENTRY, min_val: int = 0, max_val: int = 100, tag=None,
                 descriptor: PropertyDescriptor = None, mask=False):
        self.parent = parent
        self.name = name
        self.on_changed = on_changed  # fn(self) -> bool: True=Consumed (don't propagate to global handler)
        self.on_opening = None  # For combos as the dropdown is opened (can re-evaluate values for example).

        self.type = property_type
        self._value = value  # Backing values (used before the control exists)
        self._int_value = int_value
        self.choices = None  # Combo choices
        self.combo_editable = False  # Combo editable
        self.max_val = max_val
        self.min_val = min_val
        self.tag = tag  # Can be used for an ID or arbitrary object
        self.descriptor = descriptor
        self.mask = mask  # Entry mask (passwords etc)

        self.label = None  # The label (prompt)
        self.edit = None  # The control (once instantiated)

        self.annotation_item: PropertyItem | None = None  # Annotation item (PropertyItem) (if any)

    # --- control -> model -------------------------------------------------
    def _bubble(self, *_):
        result = False  # NOT consumed
        if self.on_changed:
            result = self.on_changed(self)
        if result is False or result is None:
            self.parent.on_changed_handler(self)

    def _text_changed(self, *_):
        self._bubble()

    def get_value(self) -> str | int:
        """
        The control's value in most cases text, but CHECKBOX and SPINBOX return int
        """
        e = self.edit
        if e is not None:
            if self.type is PropertyType.CHECKBOX:
                return 1 if e.isChecked() else 0
            if self.type is PropertyType.SPINBOX:
                return e.value()
            if self.type is PropertyType.LABEL:
                return e.text()
            if self.type is PropertyType.COMBO:
                return e.currentText()
            if isinstance(e, QPlainTextEdit):
                return e.toPlainText()
            return e.text()
        if self.type in (PropertyType.CHECKBOX, PropertyType.SPINBOX):
            return self._int_value
        return self._value

    def __str__(self):
        return self.name + ": " + str(self.get_value())

    def set_value(self, value):
        if value is None:
            value = 0 if self.type in (PropertyType.CHECKBOX, PropertyType.SPINBOX) else ""
        e = self.edit
        if e is None:
            if self.type in (PropertyType.CHECKBOX, PropertyType.SPINBOX):
                self._int_value = int(value)
            else:
                self._value = str(value)
            return
        if self.type is PropertyType.CHECKBOX:
            e.setChecked(bool(int(value)))
        elif self.type is PropertyType.SPINBOX:
            try:
                e.setValue(int(value))
            except ValueError:
                e.setValue(0)
        elif self.type is PropertyType.LABEL:
            e.setText(str(value))
        elif self.type is PropertyType.COMBO:
            e.setCurrentText(str(value))
        elif isinstance(e, QPlainTextEdit):
            e.setPlainText(str(value))
        else:
            e.setText(str(value))

    def set_on_changed(self, on_changed):
        self.on_changed = on_changed

    def set_on_opening(self, on_opening):
        self.on_opening = on_opening

    def set_choices(self, options):
        if self.type is PropertyType.COMBO and self.edit is not None:
            current = self.edit.currentText()
            self.edit.blockSignals(True)
            self.edit.clear()
            self.edit.addItems(list(options))
            self.edit.setCurrentText(current)
            self.edit.blockSignals(False)
        self.choices = list(options)

    def call_on_opening(self):
        if self.on_opening:
            self.on_opening()

        if self.descriptor:
            if self.descriptor.options_generator:
                options = self.descriptor.options_generator(self)

                # If we have a filter which DOES NOT exactly match an option item - filter
                if self.descriptor.options_filter is True:
                    text = str(self.get_value()).strip()
                    if text:
                        if text not in options:
                            options = [item for item in options if string_utils.is_match(item, text)]

                self.set_choices(options)


class _PopupCombo(QComboBox):
    """ Combo which calls back before showing its list (so options can be regenerated). """

    def __init__(self, item: PropertyItem, *args, **kw):
        super().__init__(*args, **kw)
        self._item = item

    def showPopup(self):
        self._item.call_on_opening()
        super().showPopup()


class PropertySheet(QWidget):
    """
    A property sheet (after MS .NET property sheet). A 2 column grid of NV pairs, where the values can be typed.
    """

    def __init__(self, parent=None, entries: list[str] | None = None, on_changed=None, tag=None, **_ignored):
        super().__init__(parent)

        self.on_changed = on_changed
        self.entries: list[PropertyItem] = []
        self.tag = tag

        self.grid = QGridLayout(self)
        self.grid.setColumnStretch(1, 1)
        self.grid.setContentsMargins(0, 0, 0, 0)

        if entries:
            for item in entries:
                self.add_entry(item)

    def on_changed_handler(self, property_item):
        if self.on_changed:
            self.on_changed(property_item)

    def add_entry(self, name, value: str = "", on_changed=None, tag=None, v_space=2, descriptor=None, mask=False):
        item = PropertyItem(self, name, value=value, on_changed=on_changed, tag=tag, descriptor=descriptor, mask=mask)
        return self.add_item(item, v_space=v_space)

    def add_combo(self, name, value: str = "", choices: list[str] | None = None, on_changed=None, editable=False,
                  v_space=2, descriptor=None):
        item = PropertyItem(self, name, value=value, on_changed=on_changed, property_type=PropertyType.COMBO,
                            descriptor=descriptor)
        item.choices = choices
        item.combo_editable = editable
        return self.add_item(item, v_space=v_space)

    def add_check(self, name, value: int = 0, on_changed=None, tag=None, v_space=2, descriptor=None):
        item = PropertyItem(self, name, int_value=value, on_changed=on_changed, tag=tag,
                            property_type=PropertyType.CHECKBOX, descriptor=descriptor)
        return self.add_item(item, v_space=v_space)

    def add_spinbox(self, name, value: int = 0, on_changed=None, min_val: int = 0, max_val: int = 100, v_space=2,
                    descriptor=None):
        item = PropertyItem(self, name, int_value=value, on_changed=on_changed, property_type=PropertyType.SPINBOX,
                            min_val=min_val, max_val=max_val, descriptor=descriptor)
        return self.add_item(item, v_space=v_space)

    def add_label(self, name, value: str = "", v_space=2, descriptor=None):
        """
        A label has NAME and VALUE - so it can act as column headings
        """
        item = PropertyItem(self, name, value=value, property_type=PropertyType.LABEL, descriptor=descriptor)
        return self.add_item(item, v_space=v_space)

    @staticmethod
    def _color_css(color):
        return f"color: {color};" if color else ""

    def add_item(self, item: PropertyItem, v_space=2) -> PropertyItem:
        """
        Adds an item (model) to the property sheet UI.
        """
        self.entries.append(item)
        i = len(self.entries) - 1

        foreground = None
        item_foreground = None
        lines = 1
        read_only = False
        tip_text = None
        annotation = None
        annotation_color = None

        if item.descriptor:
            if isinstance(item.descriptor.style, str):
                item.descriptor.style = PropertyStyle(prompt_text_color=item.descriptor.style,
                                                      item_text_color=item.descriptor.style)
            foreground = item.descriptor.style.prompt_text_color
            item_foreground = item.descriptor.style.item_text_color
            lines = item.descriptor.lines
            tip_text = item.descriptor.tool_tip_text
            annotation = item.descriptor.annotation
            annotation_color = item.descriptor.annotation_color
            read_only = item.descriptor.read_only

        item.label = QLabel(item.name)
        if foreground:
            item.label.setStyleSheet(self._color_css(foreground))
        if tip_text:
            Tooltip(item.label, text=tip_text)

        label_align = Qt.AlignmentFlag.AlignVCenter
        match item.type:
            case PropertyType.ENTRY:
                if lines == 1:
                    e = QLineEdit(str(item._value))
                    e.setReadOnly(read_only)
                    if item.mask:
                        e.setEchoMode(QLineEdit.EchoMode.Password)
                    e.textChanged.connect(item._text_changed)
                else:
                    label_align = Qt.AlignmentFlag.AlignTop
                    e = QPlainTextEdit(str(item._value))
                    e.setReadOnly(read_only)
                    e.setFixedHeight(e.fontMetrics().lineSpacing() * lines + 12)
                    e.textChanged.connect(item._text_changed)
            case PropertyType.COMBO:
                e = _PopupCombo(item)
                e.setEditable(item.combo_editable)
                e.addItems(list(item.choices or []))
                e.setCurrentText(str(item._value))
                if item.combo_editable:
                    e.editTextChanged.connect(item._text_changed)
                else:
                    e.currentTextChanged.connect(item._text_changed)
            case PropertyType.CHECKBOX:
                e = QCheckBox()
                e.setChecked(bool(item._int_value))
                e.stateChanged.connect(item._bubble)
            case PropertyType.LABEL:
                e = QLabel(str(item._value))
                if item_foreground:
                    e.setStyleSheet(self._color_css(item_foreground))
            case _:
                e = QSpinBox()
                e.setRange(item.min_val, item.max_val)
                e.setValue(int(item._int_value))
                e.valueChanged.connect(item._bubble)
        item.edit = e
        e.setEnabled(True)

        self.grid.addWidget(item.label, i, 0, label_align)
        self.grid.addWidget(e, i, 1)
        # Keep the rows packed at the top - spare space goes below the last row
        self.grid.setRowStretch(i, 0)
        self.grid.setRowStretch(i + 1, 1)

        if annotation:
            descriptor = PropertyDescriptor(attribute="annotate", style=PropertyStyle(item_text_color=annotation_color))
            item.annotation_item = self.add_label("", annotation, v_space=0, descriptor=descriptor)

        return item

    def remove_item(self, item):
        try:
            if item.annotation_item:
                self.remove_item(item.annotation_item)
                item.annotation_item = None
            self.entries.remove(item)
            item.label.deleteLater()
            item.edit.deleteLater()
        except ValueError:
            ...

    def empty(self):
        while len(self.entries):
            self.remove_item(self.entries[0])

    def set_on_changed(self, on_changed):
        self.on_changed = on_changed
