import tkinter
import tkinter as tk
from tkinter import LabelFrame, ttk, scrolledtext
import logtools.glass_commands as glass


class CommandsFrame(LabelFrame):

    def pick_chosen(self, dummy):
        print("Pick combo: " + self.combo_cmd.get())

        cmd_title = self.combo_cmd.get()
        if len(cmd_title) > 0:
            cmd = self.glass_commands.get_cmd_by_title(cmd_title)
            desc = cmd.get_description()
            if self.text_desc is not None:
                text_desc = self.text_desc
                text_desc.configure(state='normal')
                text_desc.delete(1.0, tk.END)
                text_desc.insert(1.0, desc)
                text_desc.configure(state='disabled')

            command_string = cmd.generate_ssh_command()
            self.text_command.delete(1.0, tk.END)
            self.text_command.insert(1.0, command_string)

    def run_chosen(self):
        cmd_title = self.combo_cmd.get()
        if len(cmd_title) > 0:
            cmd = self.glass_commands.get_cmd_by_title(cmd_title)
            if cmd is None:
                return
            self.run_glass_command(cmd.generate_ssh_command())

    def __init__(self, parent, llama):
        super().__init__(parent, text="Commands", borderwidth=1, relief="solid", padx=10, pady=10)
        self.llama = llama

        # Delegate
        self.run_glass_command = None
        self.glass_commands = glass.get_commands()

        combo_list = self.glass_commands.get_cmd_name_list()
        self.combo_cmd = ttk.Combobox(self, values=combo_list, state="readonly")
        # Fires on selection rather than after loss of focus
        self.combo_cmd.bind("<<ComboboxSelected>>", self.pick_chosen)
        # self.combo_cmd.grid(column=0, row=0, columnspan=3, sticky=tk.EW)
        self.combo_cmd.pack(fill="x")

        # self.combo_cmd.current()

        desc_label = tk.Label(self, text="Description")
        desc_label.pack(side="top", anchor=tk.W)
        self.text_desc = tkinter.Text(self, wrap="word", height=4, state="normal")
        self.text_desc.pack(fill="x", expand=True)

        label_command = tk.Label(self, text="Command")
        label_command.pack(side="top", anchor=tk.W)
        self.text_command = scrolledtext.ScrolledText(self, wrap="word", height=3)
        self.text_command.pack(fill="x", expand=True)

        button_run = ttk.Button(self, text="Run", command=self.run_chosen)
        button_run.pack(side="right")

