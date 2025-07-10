import base64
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

    def set_encoded(self, name, value):
        encoded_value = base64.b64encode(bytes(value, "utf-8")).decode("utf-8")
        self.set(name, encoded_value)

    def get_decoded(self, name, default=None):
        encoded_value = self.get(name, default)
        if encoded_value is None:
            return default
        try:
            decoded_value = base64.b64decode(encoded_value).decode("utf-8", errors="ignore")
            return decoded_value
        except Exception as e:
            print(f"Error decoding value for {name}: {e}")
            return default

    def save(self):
        path = self.path

        print("Saving: " + path)

        file = open(path, "w")
        # magic happens here to make it pretty-printed
        file.write(json.dumps(self.data, indent=4))
        file.close()
