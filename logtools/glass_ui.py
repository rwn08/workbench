import pprint
import tkinter.messagebox
from tkinter import *
from tkinter import ttk, scrolledtext

import llama_device as ll
import tkinter as tk
import glass_commands as glass
import json as json

from logtools.glassuisettings import GlassUiSettings
from logtools.ui.commands_frame import CommandsFrame
from logtools.ui.logs_frame import LogsFrame
from logtools.ui.output_frame import OutputFrame
from logtools.ui.video_frame import VideoFrame

"""
Tabs
    Debug/video
    Screen capture
    Logs
    Images
"""


# TODO: Copy/purge logs


# TODO: Re-flash
# TODO: Main UI as class - manage local vars
# TODO: Commands - support raw


def focus_out_ip(val):
    """
    Focus out only fires when something else gets keyboard focus.
    So if you change IP value and exit this doesn't trigger (see key_ip)
    """
    print('focus out - disabled')
    return


def key_ip(val):
    """

    """
    ip = val.get()
    print('key:' + ip)
    llama.ip = ip
    settings.set_ip(ip)


def ssh_timeout():
    tk.messagebox.showwarning("Warning",
                              "Unable to communicate with Glass device. Please check the Glass IP.\n\nVPN "
                              "use can also cause this.")


def click_info():
    print("Info")
    json_str = '{"jsonrpc":"2.0","id":"3","method": "DeviceInfo.1.systeminfo"}'
    cmd = glass.generate_curl_rpc(json_str)
    run_glass_cmd(cmd)


def run_glass_cmd(cmd):

    # Interesting idea - handle multiple types, but not yet needed
    # if type(cmd) == glass.Command:
    #     print("Command")
    #
    # else:
    #     print("String")

    # TODO: Option for non-ssh commands (i.e. Cherry/ADB etc)
    response_array = llama.post_ssh_command(cmd)
    if len(response_array) > 0:
        # TODO: Consider an object for the output and injecting this.
        global output_frame
        output_frame.raw_text_output = "".join(response_array)
        output_frame.update_output_panel(output_frame.raw_text_output)



def on_closing():
    if tk.messagebox.askokcancel("Quit", "Do you want to quit?"):
        settings.save()
        root.destroy()


def donothing():
    # TODO: Remove me
    win = Toplevel(root)
    button = Button(win, text="Do nothing button")
    button.pack()


def dialog_about():
    # TODO: Add detail for About box
    tk.messagebox.showinfo("showinfo", "Glass UI\n2023")


def copy_to_clipboard(text):
    global root
    root.clipboard_clear()
    root.clipboard_append(text)

# MAIN ======================================================================

# Configure ------------
settings = GlassUiSettings()

llama = ll.LlamaDevice(settings.ip, vpn_check=False)
llama.callback_ssh_timeout = ssh_timeout

# UI =======================================================
root = Tk()
root.title("Glass UI")
root.protocol("WM_DELETE_WINDOW", on_closing)

# Menu =====
menubar = Menu(root)

file_menu = Menu(menubar, tearoff=0)

file_menu.add_command(label="Open (TODO)", command=donothing)
file_menu.add_separator()
# destroy DOESN'T trigger the on_closing fn
file_menu.add_command(label="Exit", command=on_closing)
menubar.add_cascade(label="File", menu=file_menu)

edit_menu = Menu(menubar, tearoff=0)
edit_menu.add_command(label="Delete (TODO)", command=donothing)
edit_menu.add_command(label="Select All (TODO)", command=donothing)
menubar.add_cascade(label="Edit", menu=edit_menu)

help_menu = Menu(menubar, tearoff=0)
# help_menu.add_command(label="Help Index", command=donothing)
help_menu.add_command(label="About...", command=dialog_about)
menubar.add_cascade(label="Help", menu=help_menu)

# Don't think you can get rid of the Python menu item
# menubar.delete(0)

root.config(menu=menubar)
frm_main = ttk.Frame(root, padding=10)
frm_main.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

# bg = "red"  # debug
bg = None

# IP ========================================================================
ip_frame = Frame(frm_main, bg=bg, padx=10, pady=10)
ttk.Label(ip_frame, text="Glass IP").grid(column=0, row=0, sticky=tk.W)
# https://stackoverflow.com/questions/6548837/how-do-i-get-an-event-callback-when-a-tkinter-entry-widget-is-modified
ip_var = StringVar()
ip_var.trace("w", lambda name, index,mode, var=ip_var: key_ip(var))
entry = ttk.Entry(ip_frame, textvariable=ip_var)
entry.grid(column=1, row=0, columnspan=2)
entry.insert(0, settings.get_ip())
entry.bind('<FocusOut>', focus_out_ip)
# This fires BEFORE the entry is updated! - No good.
# entry.bind('<Key>', key_ip)

ip_frame.pack(side=tk.TOP)

# PAGES =======

style = ttk.Style()
style.configure("BW.TNotebook", foreground="black", background="blue")
tabControl = ttk.Notebook(frm_main, style="BW.TNotebook", padding=10)
style2 = ttk.Style()
style2.configure("BW.TFrame", foreground="black", background="green")

frm_device = ttk.Frame(tabControl, borderwidth=3, style="BW.TFrame")
frm_logs = LogsFrame(tabControl, llama)
frm_images = ttk.Frame(tabControl, padding=10, borderwidth=3, style="BW.TFrame")

frm_device.pack(fill='both', expand=True)
frm_logs.pack(fill='both', expand=True)
frm_images.pack(fill='both', expand=True)

# button_test = ttk.Button(frm_logs, text="Hello")
# button_test.pack(side=tk.TOP)

tabControl.add(frm_device, text='Device')
tabControl.add(frm_logs, text='Logs')
tabControl.add(frm_images, text='Images')

tabControl.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# LEFT PANEL ==================================
left_frame = ttk.Frame(frm_device)
# Video =====
vdb_frame = VideoFrame(left_frame, llama=llama)
vdb_frame.grid(column=0, row=1, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
vdb_frame.columnconfigure(0, weight=2)

# Info =====

vdb_overlay_off = ttk.Button(left_frame, text="System info", command=click_info)
vdb_overlay_off.grid(column=0, row=3)

# Cmds =====

commands_frame = CommandsFrame(left_frame, llama=llama)
commands_frame.grid(column=0, row=4, columnspan=3, pady=10, sticky=tk.W + tk.E)
frm_device.columnconfigure(0, weight=2)
# Command delegate
commands_frame.run_glass_command = run_glass_cmd

left_frame.pack(side=tk.LEFT, anchor=tk.NW, padx=10)

# RIGHT HAND PANEL ============================

# Output =====

output_frame = OutputFrame(frm_device, settings=settings)
output_frame.pack(side=tk.LEFT, fill=BOTH, expand=True)
output_frame.copy_to_clipboard = copy_to_clipboard
#  END of UI ================


w, h = frm_device.grid_size()

print(f"{w} + {h}")

# Regenerate the cmds source if needed (e.g. inserting a new param)
# glass.cmds_reserialise()

root.mainloop()
