import json
import os as os

class glass_ui_settings:

    def __init__(self):

        path = os.path.join(os.getcwd(), "glass_ui_settings.json")
        self.path = path
        self.data = {}

        print(path)

        if os.path.exists(path):
            file = open(path, "r")
            self.data = json.load(file)
            file.close()

    def set(self, name, value):
        self.data[name] = value

    def get(self, name):
        result = self.data.get(name)
        return result

    def save(self):
        path = self.path

        print("Saving: " + path)

        file = open(path, "w")
        # magic happens here to make it pretty-printed
        file.write(json.dumps(self.data, indent=4))
        file.close()
