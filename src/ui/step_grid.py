import tkinter as tk

from method_dictionary import MethodDictionary
from script_step import ScriptStep
from state_validator import StateValidator
from ui.object_grid import ObjectGrid
from validator_result import ValidatorResult


# FIXME: Delete validator - doesn't work! It goes from grid, but not from the script (JSON)


class TextAnimation:
    animation_frames = ["  .", " ..", "...", ".. ", ".  "]

    def __init__(self, frames=None):
        self.ticker_frame = 0
        self.frames = frames
        if not self.frames:
            self.frames = TextAnimation.animation_frames

    def get_frame(self):
        self.ticker_frame += 1
        if self.ticker_frame >= len(self.frames):
            self.ticker_frame = 0
        return self.frames[self.ticker_frame]


class StepGrid(ObjectGrid):
    """
    StepGrid is the table of test steps in the Script Editor - it is an app specific component.
    """

    def __init__(self, *args, **kwargs):
        columns = ('#01', '#02', '#03', '#04', '#05', '#06')
        displaycolumns = ["#01", "#02", "#03", "#04", "#05", "#06"]
        super().__init__(*args, columns=columns, displaycolumns=displaycolumns, **kwargs)

        self.animation = TextAnimation()

        grid = self
        grid.column('#0', stretch=True, minwidth=100, width=150, anchor='w')
        grid.column('#01', stretch=False, anchor='n', width=200)
        grid.column('#02', stretch=False, anchor='n', width=80)
        grid.column('#03', stretch=False, anchor=tk.E, width=75)
        grid.column('#04', stretch=False, anchor=tk.E, width=75)
        grid.column('#05', stretch=False, anchor='n', width=35)
        grid.column('#06', stretch=False, anchor='n', width=35)

        self.show_step_headings()

        self.method_dict = MethodDictionary()
        self.method_dict.add_method(ScriptStep, self.show_step_headings)
        self.method_dict.add_method(StateValidator, self.show_validator_headings)
        self.method_dict.add_default_method(self.show_step_headings)

    def on_selection_update(self, obj):
        self.method_dict.invoke(obj)

    def show_step_headings(self, _step=None):
        grid = self
        grid.heading('#0', text=' Step ', anchor='w')
        grid.heading('#01', text='Value', anchor='center')
        grid.heading('#02', text='Label', anchor='center')
        grid.heading('#03', text='Delay', anchor=tk.E)
        grid.heading('#04', text='Wait', anchor=tk.E)
        grid.heading('#05', text='Valid', anchor='center')
        grid.heading('#06', text='Pass', anchor='center')

    def show_validator_headings(self, _validator=None):
        grid = self
        grid.heading('#0', text=' Step ', anchor='w')
        grid.heading('#01', text='Pass key', anchor='center')
        grid.heading('#02', text='Pass value', anchor='center')
        grid.heading('#03', text='Fail key', anchor=tk.E)
        grid.heading('#04', text='Fail value', anchor=tk.E)
        grid.heading('#05', text='Valid', anchor='center')
        grid.heading('#06', text='Hit', anchor='center')

    def step_to_values(self, obj: ScriptStep):
        valid = "⚠️"
        if obj.is_valid():
            valid = "✓"
        label = obj.label
        if not label:
            label = ''

        value = obj.to_value()

        success = "-"
        if obj.result:
            if obj.result.is_error():
                success = "✕"
            else:
                if obj.get_pending_state_resolution():
                    success = "?"
                else:
                    success = "✓"
        elif obj.is_running():
            if obj.parent and obj.parent.is_paused():
                success = "⏸"
            else:
                success = self.animation.get_frame() + "⬅︎"
        elif obj.validator_result:
            result: ValidatorResult = obj.validator_result
            success = "v"
            if result.timeout:
                success += "T"

        values = (value, label, obj.delay_ms, obj.wait_ms, valid, success)
        return values

    def add_step(self, obj: ScriptStep, text):
        values = self.step_to_values(obj)
        iid = super().add_object(obj=obj, text=text, values=values)
        self.update_object(obj)  # Re-styles item (includes disabled)
        if len(obj.validators):
            for validator in obj.validators:
                self.add_validator(iid, obj, validator)

        return iid

    def update_object(self, obj):
        entry_id = self.find_object_id(obj)

        # If the object is not in the grid (if we've rebuilt the grid), don't try to update it.
        if entry_id is None:
            return

        values = ("Unknown type", str(obj))
        disabled = False
        name = ""
        if isinstance(obj, ScriptStep):
            values = self.step_to_values(obj)
            disabled = obj.disabled
            name = obj.name
        elif isinstance(obj, StateValidator):
            values = self.validator_to_values(obj)
            name = "Validator"
        print(f"Updating id:{entry_id} name:{name} value:{values}")
        try:
            self.item(entry_id, text=name, values=values)
        except tk.TclError:
            print(f"Failed to update id:{entry_id} name:{name} value:{values}")

        prefix = ""
        if not disabled:
            prefix = '-'
        self.style_grid_item(obj, modify_tags=[prefix + "disabled"])

    def validator_to_values(self, obj: StateValidator):
        valid = "⚠️"
        if obj.is_valid():
            valid = "✓"
        hit = "-"

        validator_result: ValidatorResult or None = obj.validator_result
        if validator_result:
            if validator_result.success:
                hit = "✓"
            if validator_result.fail:
                hit = "✕"
            if validator_result.timeout:
                hit = "⏱️"

        values = (obj.pass_key, obj.pass_value, obj.fail_key, obj.fail_value, valid, hit)
        return values

    def add_validator(self, parent_iid, obj: ScriptStep, validator):
        sub_values = self.validator_to_values(validator)
        child_iid = super().add_object(parent_iid, obj=validator, text="Validator", values=sub_values)
        validator.iid = child_iid
        self.open_children(parent_iid)
