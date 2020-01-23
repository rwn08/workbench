class IndexItem:
    def __init__(self, name, value):
        self.desc = ""
        self.name = name
        self.value = value


class Index:
    def __init__(self):
        self.items = {}

    def load(self, file_path):

        with open(file_path) as file:
            lines = file.readlines()
            item = None

            for line in lines:
                if len(line) > 0:
                    if not line.startswith("#"):
                        if line[0].isdigit():
                            # new entry
                            nv = line.split("\t", 2)
                            if len(nv) == 2:
                                name = nv[0]
                                item = IndexItem(name, nv[1])
                                self.items[name] = item
                        elif line.startswith("\t"):
                            if item is not None:
                                item.desc += line.lstrip("\t")

    def dump(self):
        for name, idx in self.items.items():
            print(f"{name} = {idx.value}")
            if len(idx.desc) > 0:
                print(f"  {idx.desc}")
