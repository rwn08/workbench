"""
Interesting - doesn't work. The "Type something..." placeholder becomes the text if you add text then use the 'x' button.
"""
import tkinter as tk


class PlaceholderEntry(tk.Frame):
    def __init__(self, master=None, placeholder="Enter text...", **kwargs):
        super().__init__(master)

        self.placeholder = placeholder
        self.has_placeholder = True
        self.text_color = "white"

        self.entry = tk.Entry(self, fg='grey', **kwargs)
        self.entry.pack(fill=tk.BOTH, expand=True)

        # Create a round-looking button using padding and styling
        self.clear_button = tk.Button(self, text='✕', command=self.clear_text,
                                      relief=tk.FLAT, padx=0, pady=0, bd=0,
                                      font=('Arial', 10), fg='grey', bg='white',
                                      activeforeground='red', activebackground='lightgrey',
                                      cursor='hand2', width=2, height=1)
        self.clear_button.place(relx=1.0, x=-18, rely=0.5, anchor='e')

        # Hover effects
        self.clear_button.bind("<Enter>", self._on_hover)
        self.clear_button.bind("<Leave>", self._on_leave)

        self.entry.insert(0, self.placeholder)

        self.entry.bind("<FocusIn>", self._clear_placeholder)
        self.entry.bind("<FocusOut>", self._add_placeholder)
        # Bind to all keys
        self.entry.bind("<Key>", self._add_key)

    def _on_hover(self, event):
        self.clear_button.config(fg='red', bg='lightgrey')

    def _on_leave(self, event):
        self.clear_button.config(fg='grey', bg='white')

    def clear_text(self):
        self.entry.delete(0, tk.END)
        self._add_placeholder()

    def _add_placeholder(self, event=None):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg='grey')
            self.has_placeholder = True

    def _clear_placeholder(self, event=None):
        if self.has_placeholder:
            self.entry.delete(0, tk.END)
            self.entry.config(fg=self.text_color)
            self.has_placeholder = False

    def _add_key(self, event=None):
        print(f"key: {event.char}")
        if self.has_placeholder:
            self.entry.delete(0, tk.END)
            self.entry.config(fg=self.text_color)
            self.has_placeholder = False

    def get(self):
        return "" if self.has_placeholder else self.entry.get()


# Example usage
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Entry with Round Clear Button")

    entry_widget = PlaceholderEntry(root, placeholder="Prompt text...")
    entry_widget.pack(padx=10, pady=10, fill=tk.X)
    entry_widget2 = PlaceholderEntry(root, placeholder="Are we fixed..?")
    entry_widget2.pack(padx=10, pady=10, fill=tk.X)

    root.mainloop()
