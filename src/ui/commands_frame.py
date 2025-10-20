import tkinter
import tkinter as tk
from tkinter import ttk, scrolledtext
import glass_commands as glass
from ui.style_utils import UiPalette
from ui.tk_utils import TkUtils
from ui.wbscrolledtext import WbScrolledText


class CommandsFrame(ttk.LabelFrame):
    """
    The UI frame for the commands list.
    """

    def pick_chosen_group(self, dummy):
        print("Pick combo group: " + self.group_combo.get())

        # Generate command list (text)
        value = self.group_combo.get()
        cmds = self.glass_commands.get_cmd_name_list('group', value)

        self.combo_cmd['values'] = cmds

    def chosen_group_changed(self, idx, val, op):
        """
        Text that doesn't match group name is a search across several command fields.
        """
        filter_text = self.filter_var.get()
        print("Changed combo gro-v: " + filter_text)
        if filter in self.group_list:
            self.pick_chosen_group(None)
        else:
            cmds = self.glass_commands.get_cmd_name_list(['title', 'command', 'description', 'target'], filter_text,
                                                         exact_match=False)
            self.combo_cmd['values'] = cmds

    def pick_chosen(self, dummy):
        print("Pick combo: " + self.combo_cmd.get())

        # Chosen index (unused)
        idx = self.combo_cmd.current()

        cmd_title = self.combo_cmd.get()
        if len(cmd_title) > 0:
            cmd = self.glass_commands.get_cmd_by_title(cmd_title)

            self.show_command(cmd)

    def show_command(self, cmd):
        """
        Show the command details in the UI.
        @param cmd:
        """
        if not cmd:
            print("Command == None - nothing to show")
            return

        desc = cmd.get_description()
        alias = cmd.get_alias()

        if self.text_desc is not None:
            text_desc = self.text_desc
            text_desc.configure(state='normal')
            text_desc.delete(1.0, tk.END)
            text_desc.insert(1.0, desc)
            if alias:
                text_desc.insert(tk.END, '\n\nScripting alias: "', UiPalette.ColorNames.LOWLIGHT)
                text_desc.insert(tk.END, alias, UiPalette.ColorNames.ACCENT1)
                text_desc.insert(tk.END, '"', UiPalette.ColorNames.LOWLIGHT)
            text_desc.configure(state='disabled')

        cmd_type = cmd.get_target()
        self.combo_cmd_types.set(cmd_type)
        cmd_format = cmd.get_format()
        self.combo_cmd_formats.set(cmd_format)
        cmd_switches = cmd.get_switches()
        self.text_switches.delete(1.0, tk.END)
        if cmd_switches:
            self.text_switches.insert(1.0, cmd_switches)

        command_string = cmd.generate_full_command()
        self.text_command.delete(1.0, tk.END)
        self.text_command.insert(1.0, command_string)

    def run_visible_command(self):
        """
        Runs the command in the 'command' text box (even if it's been edited)
        """
        cmd = self.text_command.get(1.0, tk.END)
        if len(cmd) > 0:
            cmd_type = self.combo_cmd_types.get()
            cmd_format = self.combo_cmd_formats.get()
            cmd_switches = self.text_switches.get(1.0, tk.END).strip('\n')
            if not cmd_switches:
                cmd_switches = None

            output_is_json = (cmd_format == "json")
            self.run_glass_command(cmd, cmd_type, output_is_json, cmd_switches)

    def relay_visible_command(self):
        """
        XXX: This is a test of a second button to use the RDK relay server
        """
        cmd = self.text_command.get(1.0, tk.END).strip()
        if len(cmd) > 0:
            cmd_type = self.combo_cmd_types.get()
            cmd_format = self.combo_cmd_formats.get()
            cmd_switches = self.text_switches.get(1.0, tk.END).strip('\n')
            if not cmd_switches:
                cmd_switches = None

            output_is_json = (cmd_format == "json")
            # self.run_glass_command(cmd, cmd_type, output_is_json, cmd_switches)

            # Create HTTP post to relay server
            import requests
            url = "http://localhost:5000/command"
            payload = {
                "command": cmd,
                "type": cmd_type,
                "format": cmd_format,
                "switches": cmd_switches
            }
            headers = {
                "Content-Type": "application/json"
            }
            try:
                response = requests.post(url, json=payload, headers=headers)
                if response.status_code == 200:
                    print("Command sent successfully to relay server.")
                    print("Response:", response.json())
                else:
                    msg = f"Failed to send command. Status code: {response.status_code}"
                    print(msg)
                    self.output_handler(msg)

            except Exception as e:
                print(f"Error sending command to relay server: {e}")

    def output_handler(self, output: str):
        """
        Handle output from command execution.
        @param output:
        """
        if self.output_delegate:
            self.output_delegate(output)

    def __init__(self, parent, llama):
        super().__init__(parent, text="Commands", padding=10)
        self.llama = llama

        # Delegate
        self.run_glass_command = None
        self.glass_commands = glass.get_default_commands()
        self.output_delegate = None

        group_frame = ttk.Frame(self)

        group_label = ttk.Label(group_frame, text="Search/Filter", padding=5)
        group_label.pack(side=tk.LEFT, anchor=tk.E)

        self.group_list = list(self.glass_commands.get_cmd_attribute_set('group'))
        self.group_list.sort()
        self.group_list.insert(0, 'All')
        self.filter_var = tk.StringVar()
        # trace is deprecated, needs trace_add instead, param becomes 'write'
        self.filter_var.trace_add('write', self.chosen_group_changed)
        self.group_combo = ttk.Combobox(group_frame, values=self.group_list, textvariable=self.filter_var)
        self.group_combo.bind("<<ComboboxSelected>>", self.pick_chosen_group)
        self.group_combo.pack(side=tk.RIGHT, anchor=tk.E)

        group_frame.pack(side=tk.TOP, anchor=tk.E)

        combo_list = self.glass_commands.get_cmd_name_list()
        self.combo_cmd = ttk.Combobox(self, values=combo_list, state="readonly")

        # Fires on selection rather than after loss of focus
        self.combo_cmd.bind("<<ComboboxSelected>>", self.pick_chosen)
        self.combo_cmd.pack(fill="x", pady=(5, 10))

        desc_label = ttk.Label(self, text="Description")
        desc_label.pack(side="top", anchor=tk.W)
        self.text_desc = WbScrolledText(self, wrap="word", height=5, state="normal")
        self.text_desc.pack(fill="x", expand=True, pady=(0, 10))
        TkUtils.default_text_styles(self.text_desc)

        label_command = ttk.Label(self, text="Command")
        label_command.pack(side="top", anchor=tk.W)
        self.text_command = WbScrolledText(self, wrap="word", height=4)
        self.text_command.pack(fill="x", expand=True, pady=(0, 10))

        target_label = ttk.Label(self, text="Target")
        target_label.pack(side=tk.LEFT, padx=(0, 5))
        combo_command_types_list = list(self.glass_commands.get_cmd_attribute_set("target"))
        self.combo_cmd_types = ttk.Combobox(self, width=10, values=combo_command_types_list, state="readonly")
        self.combo_cmd_types.pack(side=tk.LEFT)

        out_label = ttk.Label(self, text="Output format")
        out_label.pack(side=tk.LEFT, padx=(10, 5))
        combo_command_formats_list = list(self.glass_commands.get_cmd_attribute_set("format"))
        self.combo_cmd_formats = ttk.Combobox(self, width=10, values=combo_command_formats_list, state="readonly")
        self.combo_cmd_formats.pack(side=tk.LEFT, padx=(0, 10))

        switches_label = ttk.Label(self, text="SSH switches")
        switches_label.pack(side=tk.LEFT, padx=(10, 5))
        self.text_switches = tkinter.Text(self, width=10, height=1, state="normal")
        self.text_switches.pack(side=tk.LEFT, padx=(0, 10))

        # ttk.Button on Mac apparently doesn't respond to style backgrounds.
        # Using default="active" to prompt highlight - not sure about portability.
        button_run = ttk.Button(self, text="Run", command=self.run_visible_command, default="active")
        button_run.pack(side="right")

        button_run2 = ttk.Button(self, text="Run2", command=self.relay_visible_command)
        # button_run2.pack(side="right")
