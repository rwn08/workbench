import tkinter
from tkinter import ttk


class ImageWidgetAddIn:
    """
    An addin for widgets that can have images and support state changes.
    """

    def __init__(self, image_active=None, image_disabled=None):
        self.image_active = image_active
        self.image_disabled = image_disabled

    def config_images(self, cnf):
        refresh = False
        image_active = cnf.pop("image_active", None)
        image_disabled = cnf.pop("image_disabled", None)
        if image_active:
            self.image_active = image_active
            refresh = True
        if image_disabled:
            self.image_disabled = image_disabled
            refresh = True
        return refresh

    @classmethod
    def get_state(cls, wgt):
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
        state = str(wgt.cget("state"))
        return state

    def _apply_image_for_state(self, state, set_image):
        """
        Apply the image for the given state.
        """
        if state == "disabled":
            set_image(self.image_disabled)
        elif state == "active" or state == "normal":
            set_image(self.image_active)


class ImageLabel(ttk.Label, ImageWidgetAddIn):
    """
    A label that can be clicked and has an image.
    """

    def __init__(self, master, image=None, *, image_active=None, image_disabled=None, text=None, command=None, **kw):
        super().__init__(master, image=image, text=text, **kw)
        self.bind_id = None
        self.command = command
        self.set_command(command)

        # Add the image addin
        ImageWidgetAddIn.__init__(self, image_active=image_active, image_disabled=image_disabled)

        # Assume if we use an 'image' the we intend to use that - otherwise image choice is based on state.
        if not image:
            state = ImageWidgetAddIn.get_state(self)
            self._apply_image_for_state(state, self.set_image)

        self.bind_command_handler()

    def _run_command(self, event=None):
        """
        Run the command if set.
        """
        state = ImageWidgetAddIn.get_state(self)
        if self.command and state != "disabled":
            self.command()

    def set_command(self, command):
        """
        Set the command to run when the label is clicked.
        """
        self.command = command

    def bind_command_handler(self):
        self.unbind_command_handler()
        self.bind_id = self.bind("<Button-1>", self._run_command)

    def unbind_command_handler(self):
        if self.bind_id:
            self.unbind("<Button-1>", self.bind_id)
            self.bind_id = None

    def __delete__(self, instance):
        self.unbind_command_handler()

    def destroy(self):
        self.unbind_command_handler()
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
        refresh = self.config_images(cnf)

        super().configure(**cnf)

        if "state" in cnf:
            refresh = True

        if refresh:
            state = ImageWidgetAddIn.get_state(self)
            self._apply_image_for_state(state, self.set_image)

    def config(self, **cnf):
        """
        Configure the label with the given options.
        config *should* be an alias for configure, but somehow this doesn't apply when derive class overrides the method.
        """
        self.configure(**cnf)


class ImageButton(ttk.Button, ImageWidgetAddIn):
    """
    A button that has a state images.
    """

    def __init__(self, master, image=None, *, image_active=None, image_disabled=None, **kw):
        super().__init__(master, image=image, **kw)

        # Add the image addin
        ImageWidgetAddIn.__init__(self, image_active=image_active, image_disabled=image_disabled)

        # Assume if we use an 'image' the we intend to use that - otherwise image choice is based on state.
        if not image:
            state = ImageWidgetAddIn.get_state(self)
            self._apply_image_for_state(state, self.set_image)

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
        refresh = self.config_images(cnf)

        super().configure(**cnf)

        if "state" in cnf:
            refresh = True

        if refresh:
            state = ImageWidgetAddIn.get_state(self)
            self._apply_image_for_state(state, self.set_image)

    def config(self, **cnf):
        """
        Configure the label with the given options.
        config *should* be an alias for configure, but somehow this doesn't apply when derive class overrides the method.
        """
        self.configure(**cnf)
