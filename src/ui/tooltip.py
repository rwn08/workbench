import tkinter as tk
import tkinter.ttk as ttk
from functools import partial


class ToolTipToggle:
    """ Object to provide enabled/disabled toggle on a set of tooltips. """

    def __init__(self, enabled=True):
        self.enabled = enabled


class Tooltip:
    # noinspection SpellCheckingInspection
    """
    It creates a tooltip for a given widget as the mouse goes on it.

    Source:
        https://stackoverflow.com/questions/3221956/how-do-i-display-tooltips-in-tkinter
    see:
        http://stackoverflow.com/questions/3221956/what-is-the-simplest-way-to-make-tooltips-in-tkinter/36221216#36221216
        http://www.daniweb.com/programming/software-development/code/484591/a-tooltip-class-for-tkinter

    - Originally written by vegaseat on 2014.09.09.
    - Modified to include a delay time by Victor Zaccardo on 2016.03.25.

    - Modified
        - to correct extreme right and extreme bottom behavior,
        - to stay inside the screen whenever the tooltip might go out on
          the top but still the screen is higher than the tooltip,
        - to use the more flexible mouse positioning,
        - to add customizable background color, padding, wait_time and
          wrap_length on creation
      by Alberto Vassena on 2016.11.05.

      Tested on Ubuntu 16.04/16.10, running Python 3.5.2
    """

    def __init__(self, widget, *, bg='#FFFFEA', fg='#404040', pad=(5, 3, 5, 3), text='widget info',
                 wait_time=1000, wrap_length=250, toggle: ToolTipToggle = None):

        self.wait_time = wait_time  # in milliseconds
        self.wrap_length = wrap_length  # in pixels
        self.widget = widget
        self.text = text
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", partial(self.on_leave, text="Leave"))
        # The add="+" parameter is SUPPOSED to register the next 'bind' without overwriting.
        self.widget.bind("<ButtonPress>", partial(self.on_leave, text="ButtonPress"), add="+")
        self.bg = bg
        self.fg = fg
        self.pad = pad
        self.id = None
        self.tw = None
        self.leave_lock = False
        self.toggle = toggle

    def on_enter(self, event=None):
        if self.toggle:
            if not self.toggle.enabled:
                return
        self.schedule()

    def on_leave(self, event=None, text=""):
        # print("On leave - " + text)
        if self.leave_lock:
            # print("- Leave lock")
            return
        self.unschedule()
        self.hide()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(self.wait_time, self.show)

    def unschedule(self):
        id_ = self.id
        self.id = None
        if id_:
            self.widget.after_cancel(id_)

    def show(self):
        def tip_pos_calculator(widget, label, *, tip_delta=(10, 5), pad=(5, 3, 5, 3)):
            w = widget

            s_width, s_height = w.winfo_screenwidth(), w.winfo_screenheight()

            width, height = (pad[0] + label.winfo_reqwidth() + pad[2],
                             pad[1] + label.winfo_reqheight() + pad[3])

            mouse_x, mouse_y = w.winfo_pointerxy()

            x1, y1 = mouse_x + tip_delta[0], mouse_y + tip_delta[1]
            x2, y2 = x1 + width, y1 + height

            x_delta = x2 - s_width
            if x_delta < 0:
                x_delta = 0
            y_delta = y2 - s_height
            if y_delta < 0:
                y_delta = 0

            off_screen = (x_delta, y_delta) != (0, 0)

            if off_screen:
                # print("Off screen")
                if x_delta:
                    x1 = mouse_x + tip_delta[0] - width

                if y_delta:
                    y1 = mouse_y + tip_delta[1] - height

            off_screen_again = y1 < 0  # out on the top

            if off_screen_again:
                # No further checks will be done.

                # TIP:
                # A further mod might automagically augment the wrap_length when the tooltip is too high to be
                # kept inside the screen.
                y1 = 0
            # print("x=" + str(x1) + ", y=" + str(y1))
            return x1, y1

        bg = self.bg
        fg = self.fg
        pad = self.pad
        widget = self.widget

        self.hide()  # Clean-up any previous tool-tip

        self.leave_lock = True

        # creates a toplevel window
        self.tw = tk.Toplevel(widget, height=1, width=1)

        # Leaves only the label and removes the app window
        self.tw.wm_overrideredirect(True)

        win = tk.Frame(self.tw, background=bg, borderwidth=0)
        label = tk.Label(win,
                         text=self.text,
                         justify=tk.LEFT,
                         background=bg,
                         foreground=fg,
                         relief=tk.SOLID,
                         borderwidth=0,
                         wraplength=self.wrap_length)

        label.grid(padx=(pad[0], pad[2]),
                   pady=(pad[1], pad[3]),
                   sticky=tk.NSEW)
        win.grid()

        x, y = tip_pos_calculator(widget, label)

        self.tw.wm_geometry("+%d+%d" % (x, y))
        label.bind("<Visibility>", self.on_visibility)

    def on_visibility(self, event):
        """
        There's a corner-case with tall tool-tips where if they 'hit' the bottom of screen the window that's created
        forces the owning button to get a LEAVE event - instantly closing the tool-tip. The ideal fix would ensure the
        tool-tip geometry didn't (for whatever reason) trip a LEAVE.

        This workaround works, by locking the leave event handler until the widget is visible.
        It works, but it's clunky.
        @param event:
        @return:
        """
        self.leave_lock = False

    def hide(self):
        tw = self.tw
        if tw:
            # print("Destroy " + str(self.leave_lock))
            tw.destroy()
        self.tw = None


if __name__ == '__main__':

    import random


    # noinspection SpellCheckingInspection
    def further_text():
        # texts generated at http://lorem-ipsum.perbang.dk/
        short_text = ('Lorem ipsum dolor sit amet, mauris tellus, '
                      'porttitor torquent eu. Magna aliquet lorem, '
                      'cursus sit ac, in in. Dolor aliquet, cum integer. '
                      'Proin aliquet, porttitor pulvinar mauris. Tellus '
                      'lectus, amet cras, neque lacus quis. Malesuada '
                      'nibh. Eleifend nam, in eget a. Nec turpis, erat '
                      'wisi semper')
        medium_text = ('Lorem ipsum dolor sit amet, suspendisse aenean '
                       'ipsum sollicitudin, pellentesque nunc ultrices ac '
                       'ut, arcu elit turpis senectus convallis. Ac orci '
                       'pretium sed gravida, tortor nulla felis '
                       'consectetuer, mauris egestas est erat. Ut enim '
                       'tellus at diam, ac sagittis vel proin. Massa '
                       'eleifend orci tortor sociis, scelerisque in pede '
                       'metus phasellus, est tempor gravida nam, ante '
                       'fusce sem tempor. Mi diam auctor vel pede, mus '
                       'non mi luctus luctus, lectus sit varius repellat '
                       'eu')
        long_text = ('Lorem ipsum dolor sit amet, velit eu nam cursus '
                     'quisque gravida sollicitudin, felis arcu interdum '
                     'error quam quis massa, et velit libero ligula est '
                     'donec. Suspendisse fringilla urna ridiculus dui '
                     'volutpat justo, quisque nisl eget sed blandit '
                     'egestas, libero nullam magna sem dui nam, auctor '
                     'vehicula nunc arcu vel sed dictum, tincidunt vitae '
                     'id tristique aptent platea. Lacus eros nec proin '
                     'morbi sollicitudin integer, montes suspendisse '
                     'augue lorem iaculis sed, viverra sed interdum eget '
                     'ut at pulvinar, turpis vivamus ac pharetra nulla '
                     'maecenas ut. Consequat dui condimentum lectus nulla '
                     'vitae, nam consequat fusce ac facilisis eget orci, '
                     'cras enim donec aenean sed dolor aliquam, elit '
                     'lorem in a nec fringilla, malesuada curabitur diam '
                     'nonummy nisl nibh ipsum. In odio nunc nec porttitor '
                     'ipsum, nunc ridiculus platea wisi turpis praesent '
                     'vestibulum, suspendisse hendrerit amet quis vivamus '
                     'adipiscing elit, ut dolor nec nonummy mauris nec '
                     'libero, ad rutrum id tristique facilisis sed '
                     'ultrices. Convallis velit posuere mauris lectus sit '
                     'turpis, lobortis volutpat et placerat leo '
                     'malesuada, vulputate id maecenas at a volutpat '
                     'vulputate, est augue nec proin ipsum pellentesque '
                     'fringilla. Mattis feugiat metus ultricies repellat '
                     'dictum, suspendisse erat rhoncus ultricies in ipsum, '
                     'nulla ante pellentesque blandit ligula sagittis '
                     'ultricies, sed tortor sodales pede et duis platea')

        text = random.choice([short_text, medium_text, long_text, long_text])

        return '\nFurther info: ' + text


    def main_01(wrap_length=200):

        # alias
        stuff = further_text

        root = tk.Tk()
        frame = ttk.Frame(root)

        btn_ne = ttk.Button(frame, text='North East')
        btn_se = ttk.Button(frame, text='South East')
        btn_sw = ttk.Button(frame, text='South West')
        btn_nw = ttk.Button(frame, text='North West')
        btn_center = ttk.Button(frame, text='Center')
        btn_n = ttk.Button(frame, text='North')
        btn_e = ttk.Button(frame, text='East')
        btn_s = ttk.Button(frame, text='South')
        btn_w = ttk.Button(frame, text='West')

        Tooltip(btn_nw, text='North West' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_ne, text='North East' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_se, text='South East' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_sw, text='South West' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_center, text='Center' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_n, text='North' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_e, text='East' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_s, text='South' + stuff(), wrap_length=wrap_length)
        Tooltip(btn_w, text='West' + stuff(), wrap_length=wrap_length)

        r = 0
        c = 0
        pad = 10
        btn_nw.grid(row=r, column=c, padx=pad, pady=pad, sticky=tk.NW)
        btn_n.grid(row=r, column=c + 1, padx=pad, pady=pad, sticky=tk.N)
        btn_ne.grid(row=r, column=c + 2, padx=pad, pady=pad, sticky=tk.NE)

        r += 1
        btn_w.grid(row=r, column=c + 0, padx=pad, pady=pad, sticky=tk.W)
        btn_center.grid(row=r, column=c + 1, padx=pad, pady=pad,
                        sticky=tk.NSEW)
        btn_e.grid(row=r, column=c + 2, padx=pad, pady=pad, sticky=tk.E)

        r += 1
        btn_sw.grid(row=r, column=c, padx=pad, pady=pad, sticky=tk.SW)
        btn_s.grid(row=r, column=c + 1, padx=pad, pady=pad, sticky=tk.S)
        btn_se.grid(row=r, column=c + 2, padx=pad, pady=pad, sticky=tk.SE)

        frame.grid(sticky=tk.NSEW)
        for i in (0, 2):
            frame.rowconfigure(i, weight=1)
            frame.columnconfigure(i, weight=1)

        root.rowconfigure(0, weight=1)
        root.columnconfigure(0, weight=1)

        root.title('Tooltip wrap_length = {}'.format(wrap_length))
        root.mainloop()


    def main():
        print('Trying out three different wrap_lengths:')
        for i, wl in enumerate((200, 250, 400), 1):
            print(' ', i)
            main_01(wl)
        print('Done.')


    main()
