import tkinter as tk
from functools import partial
from time import sleep
from tkinter import ttk, filedialog, messagebox

from async_monitor import AsyncMonitor, StateTrigger
from file_utils import get_project_root
from prototypes.proto_property_sheet import PropertyAdaptor, PropertyAdaptorEntry
from script_check_json_result import ScriptCheckJsonResult
from script_command_alias import ScriptCommandAlias
from script_key import ScriptKey
from script_label import ScriptLabel
from script_launch_app import ScriptLaunchApp
from script_loop import ScriptLoop
from script_rdk_command import ScriptRdkCommand
from script_ssh_command import ScriptSshCommand
from script_step import ScriptStep
from scripts.script_framework import ScriptFramework
from ui.choice_button import ChoiceButton
from ui.edit_text import EditText
from ui.monitor_grid import MonitorGrid
from ui.object_grid import ObjectGrid
from ui.step_grid import StepGrid
from ui.property_sheet import PropertySheet, PropertyItem
from ui.style_utils import STYLE_TOGGLE_BUTTON
from ui.tk_ui_utils import tk_set_text, bool_to_state
from ui.ui_components import WbWindow, WbPanedWindow
from worker_thread import WorkerState


# ----------------
# FIXME: Wire in monitors
# XXX: Re-run + pause
# XXX: Disable steps???
# FIXME: Integrate with Workbench
# ----------------

# TODO: Record keys

# Default script folder for dialogs
# Script list?

# TODO: Property enumerators (for combos like launch app)

# TODO: Sub-class paned window - make split visible
# Split / collapse window
# ----------------



class ScriptView(WbWindow):
    TAG_NAME = "ScriptView"

    def selection_changed(self, event):
        grid: ObjectGrid = event.widget
        # print("rpc selection changed: " + str(event))
        selection = grid.get_selected_objects()

        if len(selection) == 1:
            item: ScriptStep = selection[0]

            raw_fields = item.serialise_dict()
            fields = []
            for key, value in raw_fields.items():
                fields.append((key, key))
            # adaptor = PropertyAdaptor(item, self.properties, [("X", "x"), ("Name", "name", builtins.str), ("Value", "value", builtins.list), ("Enabled", "enabled", builtins.bool)])
            self.properties.empty()
            adaptor = PropertyAdaptor(item, self.properties, fields)
            adaptor.bind()
            self.properties.set_on_changed(partial(self.object_updated, grid=grid))
            self.update_idletasks()  # This fixes the property sheet NOT updating until pointer hover leaves this widget. Phew!

    def object_updated(self, property_item: PropertyItem, grid=None):
        print("Updated... " + str(property_item))
        adaptor_entry: PropertyAdaptorEntry = property_item.tag
        obj = adaptor_entry.obj

        grid.update_object(obj)

    def set_script(self, script: ScriptFramework):
        self.framework = script
        tk_set_text(self.text_req_line, script.title)
        tk_set_text(self.text_resp_line, script.description)
        self.refresh_monitors()
        self.refresh_steps()

        self.bt_save.config(state=bool_to_state(self.framework.has_path()))

    def refresh_monitors(self):
        self.grid_monitors.empty()

        framework = self.framework  # type: ScriptFramework
        for item in framework.monitors:  # type: AsyncMonitor
            a = self.grid_monitors.add_monitor(item, item.name)
            # b = self.grid_monitors.insert(a, "end", text="Subitem1", open=True)

    def refresh_steps(self):
        self.grid_steps.empty()

        framework = self.framework  # type: ScriptFramework
        for item in framework.script.steps:  # type: ScriptStep
            a = self.grid_steps.add_step(item, item.name)
            b = self.grid_steps.insert(a, "end", text="Subitem1", open=True)

    def add_step(self, type_cls):
        self.framework.script.add_step(type_cls())
        self.refresh_steps()

    def delete_selected_step(self):
        selected = self.grid_steps.selection()
        for iid in selected:
            obj = self.grid_steps.get_object(iid)
            self.grid_steps.delete(iid)
            self.framework.script.steps.remove(obj)

    def click_delete_monitor_item(self):
        selected = self.grid_monitors.selection()
        for iid in selected:
            obj = self.grid_monitors.get_object(iid)
            if type(obj) is AsyncMonitor:
                self.framework.monitors.remove(obj)
            elif type(obj) is StateTrigger:
                monitor_iid = self.grid_monitors.parent(iid)
                monitor = self.grid_monitors.get_object(monitor_iid)
                monitor.delete_state_trigger(obj)
            else:
                print("Delete not implemented for this type")
            self.grid_monitors.delete(iid)


    def sort_steps(self):
        i = 0
        for child_id in self.grid_steps.get_children():
            obj = self.grid_steps.get_object(child_id)

            # See if the object is in the script at this index - if not move it
            try:
                found_idx = self.framework.script.steps.index(obj)
                if found_idx != i:
                    self.framework.script.steps.remove(obj)
                    self.framework.script.steps.insert(i, obj)
            except ValueError as err:
                print("Resorting script steps failed! Suspect orphaned object in script steps: " + str(err))
            i += 1

    # MENU ========================================

    def dummy(self):
        ...

    def click_add_monitor(self):
        item = AsyncMonitor()
        self.framework.monitors.append(item)
        a = self.grid_monitors.add_monitor(item, item.name)

    def click_add_trigger(self):
        iids = self.grid_monitors.selection()
        if len(iids) == 0:
            messagebox.showwarning("Nothing to do", "No monitor selected.")
            return

        iid = iids[0]
        obj = self.grid_monitors.get_object(iid)
        monitor: AsyncMonitor or None = None
        if type(obj) is AsyncMonitor:
            print("Monitor")
            monitor = obj
        elif type(obj) is StateTrigger:
            print("Trigger")
            p_iid = self.grid_monitors.parent(iid)
            monitor = self.grid_monitors.get_object(p_iid)

        if monitor:
            monitor_iid = self.grid_monitors.find_object_id(monitor)
            trigger = StateTrigger()
            monitor.add_state_trigger(trigger)
            self.grid_monitors.add_trigger(monitor_iid, monitor, trigger)

            # self.refresh_monitors()

    def click_new(self):
        new_script = ScriptFramework(self.llama)
        new_script.title = "New script"
        editor = ScriptView(self.root, self.settings, self.llama, win_id=ScriptView.TAG_NAME)
        editor.set_script(new_script)

    def click_open(self):
        files = [('Scripts', '*.json'),
                 ('All Files', '*.*')]
        file_path = tk.filedialog.askopenfilename(filetypes=files)
        if file_path:
            new_script = ScriptFramework(self.llama, json_path=file_path)
            new_script.setup()
            editor = ScriptView(self.root, self.settings, self.llama, win_id=ScriptView.TAG_NAME)
            editor.set_script(new_script)

    def click_save(self):
        self.framework.save()

    def click_save_as(self):
        dir_path = get_project_root()
        name = self.framework.title.replace(" ", "_")
        if not name:
            name = "dummy"
        file_path = filedialog.asksaveasfilename(initialdir=dir_path, initialfile=name, defaultextension='.json')
        # Cancel produced '' path - which is False, but not None
        if not file_path:
            return None

        self.framework.save_as(file_path)
        # Side-effect - enable the "save" button
        self.bt_save.config(state=bool_to_state(self.framework.has_path()))

    def click_reset(self):
        self.framework.reset()

    def style_grid(self, grid: ObjectGrid):
        grid.tag_configure("current", background='darkorange', foreground='black')
        grid.tag_configure("done", background='grey', foreground='black')
        grid.tag_configure("error", background='orange', foreground='black')

    def style_grid_step(self, grid: ObjectGrid, step, tags):
        # Add None safety
        if not step:
            return
        iid = self.grid_steps.find_object_id(step)
        self.grid_steps.item(iid, tags=tags)

    def on_step_callback(self, step):
        print("View --> " + str(step))
        self.style_grid_step(self.grid_steps, step, "current")
        self.style_grid_step(self.grid_steps, self.last_step, ())
        self.last_step = step

        # if self.last_step:
        #     iid = self.grid_steps.find_object_id(self.last_step)

    def on_step_result_callback(self, step, result):
        self.grid_steps.update_object(step)



    def click_play(self):
        self.framework.script.on_step_result_callback = self.on_step_result_callback
        self.framework.script.on_step_callback = self.on_step_callback
        # self.framework.run()

        state = self.framework.script.state
        if state == WorkerState.READY:
            self.framework.run()
        elif state == WorkerState.RUNNING:
            self.framework.script.pause()
        elif state == WorkerState.PAUSED:
            self.framework.script.resume()
        sleep(0.1)  # Nasty hack to let thread wake-up
        self.update_play_state()

    def update_play_state(self):
        prompt = self.play_state_to_prompt()
        tk_set_text(self.bt_play, prompt)

    def play_state_to_prompt(self):
        state = self.framework.script.state
        prompt = "-"
        if state == WorkerState.RUNNING:
            prompt = "Pause"
        elif state == WorkerState.PAUSED:
            prompt = "▶︎"
        return prompt

    def click_rec(self):
        # self.framework.save()
        ...

    def on_title_changed(self, event):
        text = event.widget.get_text()
        self.framework.title = text
        print(text)

    def on_description_changed(self, event):
        text = event.widget.get_text()
        self.framework.description = text
        print(text)


    def __init__(self, root, settings, llama, win_id, **kwargs):
        super().__init__(root, settings=settings, llama=llama, win_id=win_id, **kwargs)

        self.framework: ScriptFramework | None = None
        self.last_step = None  # For UI updates (highlight current line during playback etc)

        self.title("Script Editor")
        self.set_size(1200, 800)

        button_style = STYLE_TOGGLE_BUTTON

        pane = WbPanedWindow(self, orient=tk.HORIZONTAL)
        pane.pack(fill=tk.BOTH, expand=True)
        self.pane = pane

        # LEFT
        frm_1 = tk.Frame(pane)
        frm_1.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        pane.add(frm_1, weight=2)

        fm = frm_1

        # FRAME: Details -----------------
        self.frm_details = ttk.LabelFrame(fm, text="Script Details", padding=10)
        self.frm_details.pack(side=tk.TOP, padx=(10, 10), pady=10, fill=tk.BOTH)

        fm = self.frm_details

        self.label_req_line_prompt = ttk.Label(fm, text="Title")
        self.text_req_line = EditText(fm, height=1)
        self.text_req_line.bind("<<TextModified>>", self.on_title_changed)
        self.label_resp_line_prompt = ttk.Label(fm, text="Description")
        self.text_resp_line = EditText(fm, height=3)
        self.text_resp_line.bind("<<TextModified>>", self.on_description_changed)

        # Monitor pane -----------------------------------------

        fm = frm_1

        self.monitor_frame = ttk.LabelFrame(fm, text="Monitor", padding=10)
        self.monitor_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        fm = self.monitor_frame
        self.grid_monitors = MonitorGrid(fm, selectmode=tk.NONE, height=4)
        self.grid_monitors.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.grid_monitors.bind('<<TreeviewSelect>>', self.selection_changed)

        # Add monitor/trigger buttons ----------------------------------
        self.monitor_controls_frame = ttk.Frame(fm)
        self.monitor_controls_frame.pack(side=tk.TOP, fill=tk.X, pady=(5,0))
        fm = self.monitor_controls_frame

        bt_delete_monitor_item = ttk.Button(fm, text="Delete", command=self.click_delete_monitor_item)
        bt_add_trigger = ttk.Button(fm, text="Add trigger", command=self.click_add_trigger)
        bt_add_monitor = ttk.Button(fm, text="Add monitor", command=self.click_add_monitor)

        bt_delete_monitor_item.pack(side=tk.LEFT, padx=(0, 5))
        bt_add_trigger.pack(side=tk.RIGHT, padx=(0, 5))
        bt_add_monitor.pack(side=tk.RIGHT, padx=(0, 5))


        fm = frm_1

        self.steps_frame = ttk.LabelFrame(fm, text="Steps", padding=10)
        self.steps_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        fm = self.steps_frame
        self.grid_steps = StepGrid(fm, selectmode=tk.NONE, height=6)

        grid = self.grid_steps
        grid.set_on_moved(self.sort_steps)
        self.style_grid(grid)
        self.grid_steps.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 5))
        self.grid_steps.bind('<<TreeviewSelect>>', self.selection_changed)

        frm_exports = ttk.Frame(fm)
        frm_exports.pack(side=tk.TOP, fill=tk.X)
        fm = frm_exports

        self.bt_delete_step = ttk.Button(fm, text="Delete", style=button_style, command=self.delete_selected_step)
        self.bt_delete_step.pack(side=tk.LEFT)

        export_choices = {
            "Key": partial(self.add_step, ScriptKey),
            "Launch App": partial(self.add_step, ScriptLaunchApp),
            "Loop": partial(self.add_step, ScriptLoop),
            "Label": partial(self.add_step, ScriptLabel),
            "RDK Command": partial(self.add_step, ScriptRdkCommand),
            "SSH Command": partial(self.add_step, ScriptSshCommand),
            "Command Alias": partial(self.add_step, ScriptCommandAlias),
            "Check JSON": partial(self.add_step, ScriptCheckJsonResult)
        }
        self.button_export_choices = ChoiceButton(fm, prompt="Add step...", entries=export_choices,
                                                  button_prompt="+")
        self.button_export_choices.pack(side=tk.RIGHT)

        # Right split view ====================================================================
        frm_2 = ttk.Frame(pane, relief="raised", borderwidth=0)
        frm_2.pack(side=tk.TOP)
        pane.add(frm_2, weight=5)

        fm = frm_2

        # DIVIDER =========
        # s = ttk.Separator(fm, orient=tk.VERTICAL)
        # s.pack(side=tk.LEFT, fill=tk.Y)
        s = tk.Frame(fm, bg="#202020", width=1, bd=0)
        s.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 8), pady=(60, 60))

        self.properties = PropertySheet(fm)
        self.properties.pack(side=tk.TOP, fill=tk.BOTH)

        # Layout ---
        self.label_req_line_prompt.pack(side=tk.TOP, fill=tk.X)
        self.text_req_line.pack(side=tk.TOP, fill=tk.X)
        self.label_resp_line_prompt.pack(side=tk.TOP, fill=tk.X)
        self.text_resp_line.pack(side=tk.TOP, fill=tk.X)

        # Menu ----------------------------------
        self.menubar = tk.Menu(self)
        # try:
        #     # Not finding a menu item is an exception
        #     item = self.menubar.index("Script")
        #     ...
        # except Exception as err:
        #     ...

        filemenu = tk.Menu(self.menubar, tearoff=0)
        filemenu.add_command(label="New", command=self.click_new)
        filemenu.add_command(label="Open", command=self.click_open)
        filemenu.add_command(label="Save", command=self.click_save, state=tk.DISABLED)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=root.quit)
        self.menubar.add_cascade(label="Script", menu=filemenu)
        self.menubar.add_cascade(label="Script", menu=filemenu)
        self.config(menu=self.menubar)

        save_item = filemenu.index("Save")
        # filemenu.entryconfig(save_item, state=tk.ACTIVE)
        ...

        # File buttons ----------------------------------
        self.file_frame = ttk.Frame(self, padding=10)
        self.file_frame.pack(side=tk.TOP, fill=tk.X)
        fm = self.file_frame

        self.bt_save = ttk.Button(fm, text="Save", command=self.click_save, state=tk.DISABLED, style=button_style)
        bt_save_as = ttk.Button(fm, text="Save as...", command=self.click_save_as)
        bt_open = ttk.Button(fm, text="Open...", command=self.click_open)
        bt_new = ttk.Button(fm, text="New", command=self.click_new)

        bt_new.pack(side=tk.LEFT, padx=(0, 5))
        bt_open.pack(side=tk.LEFT, padx=(0, 5))
        self.bt_save.pack(side=tk.LEFT, padx=(0, 5))
        bt_save_as.pack(side=tk.LEFT)

        # Playback buttons ----------------------------------
        fm = frm_2

        self.playback_frame = ttk.Frame(fm, padding=10)
        self.playback_frame.pack(side=tk.BOTTOM, fill=tk.X)
        fm = self.playback_frame

        self.bt_reset = ttk.Button(fm, text="Reset", command=self.click_reset, state=tk.DISABLED, style=button_style)
        self.bt_play = ttk.Button(fm, text="▶︎", command=self.click_play)
        self.bt_record = ttk.Button(fm, text="Rec", command=self.click_rec)

        self.bt_reset.pack(side=tk.LEFT, padx=(0, 5))
        self.bt_play.pack(side=tk.LEFT, padx=(0, 5))
        self.bt_record.pack(side=tk.LEFT, padx=(0, 5))
