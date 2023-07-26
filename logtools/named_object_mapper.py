class NamedObject:
    def __init__(self, obj, name):
        self.obj = obj
        self.name = name


class NamedObjectMapper:
    def __init__(self):
        self.map = []

    def clear(self):
        self.map.clear()

    def add(self, obj, name=None):
        if name is None:
            name = str(obj)
        self.map.append(NamedObject(obj, name))

    def to_sting_list(self):
        result = []
        for entry in self.map:
            result.append(entry.name)
        return result

    def get_namedobject(self, idx) -> NamedObject:
        return self.map[idx]

    def get_object(self, idx):
        return self.get_namedobject(idx).obj
