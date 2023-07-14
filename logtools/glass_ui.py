import pprint
import sys
import tkinter.messagebox
from tkinter import *
from tkinter import ttk, scrolledtext

import llama_device as ll
import tkinter as tk
import glass_commands as glass
import json as json

from logtools.glass_ui_settings import glass_ui_settings

"""
Tabs
    Debug/video
    Screen capture
    Logs
"""

# TODO: Tabs
# TODO: Command issued txt panel
# TODO: Output RAW or Pretty


def click_vdb_tiles_on():
    print("Video tiles on")
    l.set_video_debug_tiles()


def click_vdb_tiles_off():
    print("Video tiles off")
    l.set_video_debug_tiles_off()


def click_vdb_overlay_on():
    print("Video overlay on")
    l.set_video_debug_overlay()


def click_vdb_overlay_off():
    print("Video overlay off")
    l.set_video_debug_overlay_off()


def focus_out_ip(val):
    """
    Focus out only fires when something else gets keyboard focus.
    So if you change IP value and exit this doesn't trigger (see key_ip)
    """
    print('focus out')
    ip = entry.get()
    l.ip = ip

def key_ip(val):
    print('key')
    ip = entry.get()
    settings.set('ip', ip)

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
    response_array = l.post_ssh_command(cmd)
    if len(response_array) > 0:
        update_output_panel("".join(response_array))


def update_output_panel(json_str):
    # result = json.dumps(json_blob[0], indent=4)
    result = None
    try:
        result = pprint.pformat(json.loads(json_str))
    except:
        result = "<<< JSON PARSE FAILED - showing RAW >>>\n" + json_str
    text_output.delete(1.0, tk.END)
    text_output.insert(1.0, result)


def pick_chosen(dummy):
    print("Pick combo: " + combo_cmd.get())

    cmd_title = combo_cmd.get()
    if len(cmd_title) > 0:
        cmd = glass.get_cmd_by_title(cmd_title)
        desc = glass.cmd_desc(cmd)
        text_desc.configure(state='normal')
        text_desc.delete(1.0, tk.END)
        text_desc.insert(1.0, desc)
        text_desc.configure(state='disabled')

def run_chosen():
    cmd_title = combo_cmd.get()
    if len(cmd_title) > 0:
        cmd = glass.get_cmd_by_title(cmd_title)
        if cmd is None:
            return
        run_glass_cmd(glass.generate_curl_rpc(glass.cmd_command(cmd)))

def on_closing():
    if tk.messagebox.askokcancel("Quit", "Do you want to quit?"):
        settings.save()
        root.destroy()

def donothing():
    win = Toplevel(root)
    button = Button(win, text="Do nothing button")
    button.pack()

def dialog_about():
    tk.messagebox.showinfo("showinfo", "Glass UI\n2023")


# MAIN ========
settings = glass_ui_settings()

root = Tk()
root.title("Glass UI")
root.protocol("WM_DELETE_WINDOW", on_closing)

root.columnconfigure(0, weight=1, minsize=340)
root.rowconfigure(0, weight=1)

# Menu =====
menubar = Menu(root)

file_menu = Menu(menubar, tearoff=0)

file_menu.add_command(label="Open", command=donothing)
file_menu.add_separator()
# TODO: destroy DOESN'T trigger the on_closing fn
file_menu.add_command(label="Exit", command=on_closing)
menubar.add_cascade(label="File", menu=file_menu)

edit_menu = Menu(menubar, tearoff=0)
edit_menu.add_command(label="Undo", command=donothing)
edit_menu.add_separator()
edit_menu.add_command(label="Cut", command=donothing)
edit_menu.add_command(label="Copy", command=donothing)
edit_menu.add_command(label="Paste", command=donothing)
edit_menu.add_command(label="Delete", command=donothing)
edit_menu.add_command(label="Select All", command=donothing)
menubar.add_cascade(label="Edit", menu=edit_menu)

help_menu = Menu(menubar, tearoff=0)
# help_menu.add_command(label="Help Index", command=donothing)
help_menu.add_command(label="About...", command=dialog_about)
menubar.add_cascade(label="Help", menu=help_menu)

# Don't think you can get rid of the Python menu item
# menubar.delete(0)

root.config(menu=menubar)



frm = ttk.Frame(root, padding=10)
frm.grid(sticky=tk.NSEW)
frm.columnconfigure(0, weight=1)

# IP ======
ttk.Label(frm, text="Glass IP").grid(column=0, row=0, sticky=tk.W)
entry = ttk.Entry(frm)
entry.grid(column=1, row=0, columnspan=2)
ip = settings.get('ip')
if ip is None:
    ip = "192.168.1.20"
entry.insert(0, ip)
entry.bind('<FocusOut>', focus_out_ip)
entry.bind('<Key>', key_ip)

# Video =====
vdb_frame = LabelFrame(frm, text="Video", borderwidth=1, relief="solid", padx=10, pady=10)
vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
vdb_frame.columnconfigure(0, weight=2)

ttk.Label(vdb_frame, text="Tiles").grid(column=0, row=2, sticky=tk.W)
ttk.Label(vdb_frame, text="Overlay").grid(column=0, row=3, sticky=tk.W)

vdb_tiles_on = ttk.Button(vdb_frame, text="On", command=click_vdb_tiles_on)
vdb_tiles_on.grid(column=1, row=2)
vdb_tiles_off = ttk.Button(vdb_frame, text="Off", command=click_vdb_tiles_off)
vdb_tiles_off.grid(column=2, row=2)
vdb_overlay_on = ttk.Button(vdb_frame, text="On", command=click_vdb_overlay_on)
vdb_overlay_on.grid(column=1, row=3)
vdb_overlay_off = ttk.Button(vdb_frame, text="Off", command=click_vdb_overlay_off)
vdb_overlay_off.grid(column=2, row=3)

# Info =====

vdb_overlay_off = ttk.Button(frm, text="System info", command=click_info)
vdb_overlay_off.grid(column=0, row=4)

# Cmds =====
cmd_frame = tkinter.LabelFrame(frm, text="Commands", borderwidth=1, relief="solid", padx=10, pady=10)
cmd_frame.grid(column=0, row=5, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
cmd_frame.columnconfigure(0, weight=2)

combo_list = glass.get_cmd_name_list()
combo_cmd = ttk.Combobox(cmd_frame, values=combo_list)
# Fires on selection rather than after loss of focus
combo_cmd.bind("<<ComboboxSelected>>", pick_chosen)
combo_cmd.grid(column=0, row=0, columnspan=3, sticky=tk.EW)
combo_cmd.current()

desc_label = ttk.Label(cmd_frame, text="Description")
desc_label.grid(column=0, row=1, sticky=tk.W)
# text_desc = tkinter.Text(cmd_frame, wrap="word", height=4, state="disabled")
text_desc = tkinter.Text(cmd_frame, wrap="word", height=4, state="normal")
text_desc.grid(column=0, row=2, columnspan=2)
ttk.Button(cmd_frame, text="Run", command=run_chosen).grid(column=1, row=3)

# Output =====
# text_command = tkinter.Text(wrap="word")


text_output = tkinter.scrolledtext.ScrolledText(frm, wrap="word")
text_output.grid(column=5, row=0, rowspan=2, sticky=tk.NSEW)
text_output.insert(1.0, "Test text")



ip = entry.get()
l = ll.LlamaDevice(ip, vpn_check=False)
l.callback_ssh_timeout = ssh_timeout

w, h = frm.grid_size()

print(f"%w + %h")




# Regenerate the cmds source if needed (e.g. inserting a new param)
# glass.cmds_reserialise()

root.mainloop()
