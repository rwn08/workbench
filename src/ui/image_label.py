import tkinter
from tkinter import ttk


class ImageLabel(ttk.Label):
    """
    A label that can be clicked and has an image.
    """

    def __init__(self, master, image=None, *, image_active=None, image_disabled=None, text=None, command=None, **kw):
        super().__init__(master, image=image, text=text, **kw)
        self.bind_id = None
        self.set_command(command)

        self.image_active = image_active
        self.image_disabled = image_disabled

        # Assume if we use an 'image' the we intend to use that - otherwise image choice is based on state.
        if not image:
            state = self.get_state()
            self._apply_image_for_state(state)

    def set_command(self, command):
        self.unbind_command()
        if command:
            self.bind_id = self.bind("<Button-1>", command)

    def unbind_command(self):
        if self.bind_id:
            self.unbind("<Button-1>", self.bind_id)
            self.bind_id = None

    def __delete__(self, instance):
        self.unbind_command()

    def destroy(self):
        self.unbind_command()
        super().destroy()

    def set_image(self, image):
        """
        Set the image for the label.
        """
        self.configure(image=image)

    def configure(self, **cnf):
        """
        Configure the label with the given options.
        If the state or either of the state images are changed then we need to refresh the image.

        NOTE: "image" updates DO NOT force an additional refresh - that would be cyclic.
        """
        refresh = False

        image_active = cnf.pop("image_active", None)
        image_disabled = cnf.pop("image_disabled", None)

        if image_active:
            self.image_active = image_active
            refresh = True

        if image_disabled:
            self.image_disabled = image_disabled
            refresh = True

        super().configure(**cnf)

        if "state" in cnf:
            print("State changed:", cnf["state"])
            refresh = True

        if refresh:
            state = self.get_state()
            self._apply_image_for_state(state)

    def get_state(self):
        """
        Get the current state of the widget.

        The state is a Tcl_Obj, so we need to convert it to a string - HOWEVER importing from _tkinter is
        not recommended. So we won't be doing this...
            from _tkinter import Tcl_Obj
            if isinstance(state, Tcl_Obj):
            state = state.string

        We *could* do this:
            if not isinstance(state, str):
                if hasattr(state, "string"):
                    state = state.string
        But that still relies on the internal structure of the Tcl_Obj.
        """
        state = str(self.cget("state"))
        return state

    def _apply_image_for_state(self, state):
        """
        Apply the image for the given state.
        """

        print("Apply image for state:", state)
        if state == "disabled":
            self.set_image(self.image_disabled)
        elif state == "active" or state == "normal":
            self.set_image(self.image_active)
