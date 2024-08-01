from dict_serialisable import DictSerialisable
from oo_utils import has_method


class IdDict(dict, DictSerialisable):
    """
    A dict which acts as a list (auto generating a unique ID for new entries). Adding returns the ID of the obj
    allowing the dict to be manipulated (e.g. remove obj)
    """
    def __init__(self, parent):
        super().__init__()
        self.id_count = 0
        self.parent = parent


    def add_item(self, obj, no_dupes=False) -> int:
        if no_dupes:
            iid = self.find_key_for_value(obj)
            if iid:
                return -1
        # Okay to add
        self.id_count += 1
        self[self.id_count] = obj
        return self.id_count

    def find_key_for_value(self, obj):
        for key, value in self.items():
            if value == obj:
                return key
        return None

    def delete_matching_value(self, obj):
        key = self.find_key_for_value(obj)
        if key:
            del self[key]

    def to_json_data(self):
        result = {}
        # HACK: Finish me
        for key, value in self.items():
            if has_method(value, "to_json_data"):
                result[key] = value.to_json_data()
            else:
                result[key] = value

        return result

    @staticmethod
    def serialise_dict():
        """
        Returns a dictionary of attributes with the (constructor) default attributes.
        """
        ...
