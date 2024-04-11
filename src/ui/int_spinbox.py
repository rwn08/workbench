from tkinter import ttk


class IntSpinbox(ttk.Spinbox):
    """
    A spinbox which validates input - forcing int only.

    Based on: https://stackoverflow.com/questions/67666554/how-to-spinbox-allow-only-numeric
    """

    def __init__(self, parent, **kwargs):
        # Validation fields "%P" etc explained here:
        # https://tcl.tk/man/tcl8.5/TkCmd/entry.htm#M7
        super().__init__(parent, validate="key",
                         validatecommand=(parent.register(self.spinbox_numeric_validate), "%P"), **kwargs)

        """
        edit = ttk.Spinbox(self, textvariable=item.int_value, from_=item.min_val, to=item.max_val,
                           validate="key",
                           validatecommand=(self.register(self.spinbox_numeric_validate), "%P")
                           )
        """

    @staticmethod
    def spinbox_numeric_validate(key):
        """
        Stops user from adding non-numeric values into Spinbox.
        Except! "" or "-" are possible (accepted) entries which will throw when the underlying int_val.get() is called.
        @param key:
        @return:
        """
        print(key)
        length = len(key)

        if length == 0:
            return True

        if length == 1 and key[0] == '-':
            return True

        try:
            val = int(key)
            # Note - this doesn't range check
            return True
        except ValueError:
            return False

    def get_value(self) -> int:
        value = self.get()  # Text
        try:
            result = int(value)
            # Note - this doesn't range check
            return result
        except ValueError:
            return 0
