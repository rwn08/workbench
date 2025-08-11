import tkinter as tk
from tkinter import ttk
import colorsys

"""
Gemini Color Picker, using prompt:
    generate a python tkinter color picker control, supporting HLS and RGB color models.
"""


class ColorPicker(tk.Toplevel):
    """
    A dialog for picking a color.
    It supports both RGB and HLS color models.
    """

    def __init__(self, parent, title="Color Picker", initial_color="#ffffff"):
        """
        Initialize the Color Picker dialog.

        Args:
            parent: The parent widget.
            title (str): The window title.
            initial_color (str): The initial color in hex format (e.g., "#RRGGBB").
        """
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()  # Make this a modal dialog
        self.title(title)

        self.result_color = None
        self._initial_color = initial_color

        # This flag prevents infinite update loops between RGB and HLS sliders
        self._is_updating = False

        # --- Variables ---
        # These Tkinter variables will be linked to the sliders and entry boxes
        self.r_var = tk.IntVar(value=255)
        self.g_var = tk.IntVar(value=255)
        self.b_var = tk.IntVar(value=255)

        self.h_var = tk.DoubleVar(value=0.0)
        self.l_var = tk.DoubleVar(value=1.0)
        self.s_var = tk.DoubleVar(value=0.0)

        self.hex_var = tk.StringVar(value=initial_color)

        # --- Create Widgets ---
        self._create_widgets()

        # --- Initialize color and start main loop ---
        self._set_color_from_hex(self._initial_color)

        # Handle window close event
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)

        # Wait for the window to be closed
        self.wait_window(self)

    def _create_widgets(self):
        """Creates and lays out the widgets for the color picker."""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill="both", expand=True)

        # --- Top Section: Color Preview and Value Displays ---
        top_frame = ttk.Frame(main_frame)
        top_frame.pack(fill="x", pady=(0, 10))

        self.color_preview = tk.Label(top_frame, text="", width=10, height=5, relief="sunken", borderwidth=2)
        self.color_preview.pack(side="left", padx=(0, 10))

        value_frame = ttk.Frame(top_frame)
        value_frame.pack(side="left", fill="x", expand=True)

        # Hex Value
        ttk.Label(value_frame, text="Hex:").grid(row=0, column=0, sticky="w", padx=5)
        hex_entry = ttk.Entry(value_frame, textvariable=self.hex_var, state="readonly", width=10)
        hex_entry.grid(row=0, column=1, sticky="ew")

        # RGB Values
        ttk.Label(value_frame, text="RGB:").grid(row=1, column=0, sticky="w", padx=5)
        self.rgb_display = ttk.Label(value_frame, text="")
        self.rgb_display.grid(row=1, column=1, sticky="w")

        # HLS Values
        ttk.Label(value_frame, text="HLS:").grid(row=2, column=0, sticky="w", padx=5)
        self.hls_display = ttk.Label(value_frame, text="")
        self.hls_display.grid(row=2, column=1, sticky="w")

        # --- Control Section: Notebook with RGB and HLS tabs ---
        # Tab issue documented here: https://github.com/PySimpleGUI/PySimpleGUI/issues/6273
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill="both", expand=True, pady=10)

        # RGB Tab
        rgb_frame = self._create_rgb_tab(notebook)
        notebook.add(rgb_frame, text="RGB")

        # HLS Tab
        hls_frame = self._create_hls_tab(notebook)
        notebook.add(hls_frame, text="HLS")

        # --- Bottom Section: OK and Cancel Buttons ---
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))

        ttk.Button(button_frame, text="OK", command=self._on_ok).pack(side="right", padx=5)
        ttk.Button(button_frame, text="Cancel", command=self._on_cancel).pack(side="right")

    def _create_slider(self, parent, text, from_, to, variable, command, is_float=False):
        """Helper to create a labeled slider."""
        frame = ttk.Frame(parent)
        frame.pack(fill="x", expand=True, pady=2)
        ttk.Label(frame, text=text, width=2).pack(side="left")
        scale = ttk.Scale(frame, from_=from_, to=to, orient="horizontal", variable=variable, command=command)
        if is_float:
            scale.configure(value=variable.get())
        scale.pack(side="left", fill="x", expand=True, padx=5)
        value_label = ttk.Label(frame, width=4)
        value_label.pack(side="left")

        # Update label as slider moves
        def update_label(val):
            if is_float:
                value_label.config(text=f"{float(val):.2f}")
            else:
                value_label.config(text=f"{int(float(val))}")

        variable.trace_add("write", lambda *args: update_label(variable.get()))
        update_label(variable.get())  # initial value

    def _create_rgb_tab(self, parent):
        """Creates the content for the RGB tab."""
        frame = ttk.Frame(parent, padding="10")
        self._create_slider(frame, "R", 0, 255, self.r_var, self._on_rgb_change)
        self._create_slider(frame, "G", 0, 255, self.g_var, self._on_rgb_change)
        self._create_slider(frame, "B", 0, 255, self.b_var, self._on_rgb_change)
        return frame

    def _create_hls_tab(self, parent):
        """Creates the content for the HLS tab."""
        frame = ttk.Frame(parent, padding="10")
        self._create_slider(frame, "H", 0.0, 1.0, self.h_var, self._on_hls_change, True)
        self._create_slider(frame, "L", 0.0, 1.0, self.l_var, self._on_hls_change, True)
        self._create_slider(frame, "S", 0.0, 1.0, self.s_var, self._on_hls_change, True)
        return frame

    def _on_rgb_change(self, event=None):
        """Callback for when an RGB slider is changed."""
        if self._is_updating:
            return

        r, g, b = self.r_var.get(), self.g_var.get(), self.b_var.get()
        h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)

        self._is_updating = True
        self.h_var.set(h)
        self.l_var.set(l)
        self.s_var.set(s)
        self._is_updating = False

        self._update_displays()

    def _on_hls_change(self, event=None):
        """Callback for when an HLS slider is changed."""
        if self._is_updating:
            return

        h, l, s = self.h_var.get(), self.l_var.get(), self.s_var.get()
        r, g, b = colorsys.hls_to_rgb(h, l, s)

        self._is_updating = True
        self.r_var.set(int(r * 255))
        self.g_var.set(int(g * 255))
        self.b_var.set(int(b * 255))
        self._is_updating = False

        self._update_displays()

    def _update_displays(self):
        """Updates all visual elements (color preview, text values)."""
        r, g, b = self.r_var.get(), self.g_var.get(), self.b_var.get()
        hex_color = f"#{r:02x}{g:02x}{b:02x}"

        self.hex_var.set(hex_color)
        self.color_preview.config(background=hex_color)

        self.rgb_display.config(text=f"({r}, {g}, {b})")

        h, l, s = self.h_var.get(), self.l_var.get(), self.s_var.get()
        self.hls_display.config(text=f"({h:.3f}, {l:.3f}, {s:.3f})")

    def _set_color_from_hex(self, hex_color):
        """Sets the picker's state from a hex color string."""
        hex_color = hex_color.lstrip('#')
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)

        self.r_var.set(r)
        self.g_var.set(g)
        self.b_var.set(b)

        # Trigger an update to HLS and all displays
        self._on_rgb_change()

    def _on_ok(self):
        """Called when the OK button is pressed."""
        self.result_color = self.hex_var.get()
        self.destroy()

    def _on_cancel(self):
        """Called when the Cancel button or window close is triggered."""
        self.result_color = None
        self.destroy()


# --- Example Usage ---
if __name__ == '__main__':
    class ExampleApp(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title("Color Picker Demo")
            self.geometry("300x200")

            self.color_label = tk.Label(
                self, text="Click the button to choose a color",
                font=("Arial", 14),
                bg="#e0e0e0",
                fg="#333333",
                pady=20
            )
            self.color_label.pack(fill="both", expand=True, padx=20, pady=10)

            self.pick_button = ttk.Button(
                self,
                text="Choose Color",
                command=self.open_color_picker
            )
            self.pick_button.pack(pady=10)

            self.current_color = "#e0e0e0"

        def open_color_picker(self):
            # Create the color picker dialog
            picker = ColorPicker(self, initial_color=self.current_color)

            # The app will wait here until the picker is closed

            # Check if a color was selected (not cancelled)
            if picker.result_color:
                self.current_color = picker.result_color
                self.update_color()

        def update_color(self):
            self.color_label.config(
                bg=self.current_color,
                text=f"Selected Color:\n{self.current_color}"
            )
            # Choose contrasting text color (black or white) for readability
            r, g, b = self.winfo_rgb(self.current_color)
            # A common formula for perceived brightness
            brightness = (r * 299 + g * 587 + b * 114) / 1000
            text_color = "black" if brightness > 40000 else "white"  # Threshold is empirical
            self.color_label.config(fg=text_color)


    app = ExampleApp()
    app.mainloop()
