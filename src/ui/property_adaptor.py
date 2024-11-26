import builtins
import datetime

import time_range
from ui.property_sheet import PropertyItem, PropertyDescriptorTable


class PropertyAdaptorEntry:
    """
    Binds a property sheet entry (UI) to an object's attribute.
    """

    def __init__(self, obj, attr_name):
        self.obj = obj
        self.attr_name = attr_name
        self.property_item: PropertyItem or None = None
        self.type_converter = None
        self.valid = True  # Property to flag if the conversion failed

    def bind_entry(self, property_item: PropertyItem):
        self.property_item = property_item
        property_item.set_on_changed(self.on_changed)
        property_item.tag = self  # Add self to the property item's tag (will be visible in the callback)

    def on_changed(self, property_item: PropertyItem):
        """
        Handles the conversion and assignment of the new value to the object's attribute.
        Flags 'valid' as False if the conversion failed.
        """
        val = property_item.get_value()
        try:
            if self.type_converter:
                val = self.type_converter(val)
            setattr(self.obj, self.attr_name, val)
            self.valid = True  # Conversion succeeded
        except (AssertionError, ValueError) as err:
            print("Conversion error: " + str(err))
            self.valid = False  # Conversion failed
        return False


class PropertyAdaptor:
    """
    Populates a property sheet with fields from an object and bind changing values in property sheet to the
    bound object.
    """

    def __init__(self, obj, property_sheet, named_fields, descriptor_table: PropertyDescriptorTable = None):
        """

        @param obj:
        @param property_sheet:
        @param named_fields: Array of Tuples of ("Field property name", "field", [optional] type)
        """
        self.obj = obj
        self.property_sheet = property_sheet
        # TODO: Introduce a named field class and eliminate the tuple, which is messy.
        self.named_fields = named_fields
        self.entries: [PropertyAdaptorEntry] = []
        self.descriptor_table = descriptor_table

    def bind(self):
        property_sheet = self.property_sheet

        obj_cls = type(self.obj)
        # Lazy populate the descriptor table
        if self.descriptor_table:
            self.descriptor_table.populate_for_class(obj_cls)

        for name, attr_name, *extras in self.named_fields:
            attr_val = getattr(self.obj, attr_name)

            attr_type = None
            if len(extras) > 0:
                attr_type = extras[0]

            read_only = False

            # See if there's a descriptor table entry for it
            descriptor = PropertyDescriptorTable.safe_get_descriptor(self.descriptor_table, obj_cls, attr_name)
            if descriptor:
                if descriptor.force_type is not None:
                    attr_type = descriptor.force_type
                if descriptor.hidden is True:
                    continue
                if descriptor.read_only is True:
                    read_only = True

            # If the attribute type isn't specified in the tuple
            if not attr_type:
                attr_type = type(attr_val)

            adaptor_entry = PropertyAdaptorEntry(self.obj, attr_name)

            entry = None

            if read_only:
                entry = property_sheet.add_entry(name, attr_val, descriptor=descriptor)

            if not entry:
                match attr_type:
                    case builtins.str:
                        entry = property_sheet.add_entry(name, attr_val, descriptor=descriptor)
                    case builtins.int:
                        entry = property_sheet.add_spinbox(name, attr_val, max_val=9999999, descriptor=descriptor)
                    case builtins.list:
                        entry = property_sheet.add_combo(name, attr_val, choices=["Empty"], editable=True,
                                                         descriptor=descriptor)
                    case builtins.bool:
                        entry = property_sheet.add_check(name, attr_val, descriptor=descriptor)
                    case datetime.timedelta:
                        # On changed uses a converter function
                        entry = property_sheet.add_entry(name, attr_val, descriptor=descriptor)
                        adaptor_entry.type_converter = time_range.parse_duration
                    case _:
                        print("Unknown type for prop sheet: " + name + " type: " + str(attr_type))
                        # Review - fall back to text
                        entry = property_sheet.add_entry(name, attr_val, descriptor=descriptor)
            if entry:
                adaptor_entry.bind_entry(entry)

            # Store
            self.entries.append(adaptor_entry)

    def unbind(self):
        property_sheet = self.property_sheet
        for entry in self.entries:  # type: PropertyAdaptorEntry
            property_sheet.remove_item(entry.property_item)
