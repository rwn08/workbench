import json
import os as os


class SimpleSettings:
    """
    Generic settings JSON file
    """

    def __init__(self, path):
        self.path = path
        self.data = {}

        # print(path)

        if os.path.exists(path):
            file = open(path, "r")
            self.data = json.load(file)
            file.close()

    def set(self, name, value):
        self.data[name] = value

    def get(self, name, default=None):
        result = self.data.get(name)
        if result is None:
            self.set(name, default)
            result = default
        return result

    def save(self):
        path = self.path

        print("Saving: " + path)

        file = open(path, "w")
        # magic happens here to make it pretty-printed
        file.write(json.dumps(self.data, indent=4))
        file.close()
