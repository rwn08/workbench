import pprint
import tkinter.messagebox
from tkinter import *
from tkinter import ttk
import llama_device as ll
import tkinter as tk
import glass_commands as glass
import json as json


# TODO: Commands, summary
# TODO: Tabs
# TODO: Anchors

# TODO: Group box, video
# TODO: Command issued panel
# TODO: Menu
# TODO: Window rescale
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
    ip = entry.get()
    l.ip = ip


def ssh_timeout():
    tkinter.messagebox.showwarning("Warning",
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
        update_output_panel(response_array[0])


def update_output_panel(json_str):
    # result = json.dumps(json_blob[0], indent=4)
    result = pprint.pformat(json.loads(json_str))
    text_output.delete(1.0, tk.END)
    text_output.insert(1.0, result)


def pick_chosen():
    print("Pick: " + pick.get())
    print("Pick combo: " + combo_cmd.get())


def run_chosen():
    cmd_title = combo_cmd.get()
    if len(cmd_title) > 0:
        cmd = glass.get_cmd_by_title(cmd_title)
        if cmd is None:
            return
        run_glass_cmd(glass.generate_curl_rpc(glass.cmd_command(cmd)))


root = Tk()
root.columnconfigure(0, weight=1, minsize=340)
root.rowconfigure(0, weight=1)
frm = ttk.Frame(root, padding=10)
root.title("Glass UI")
frm.grid(sticky=tk.NSEW)
frm.columnconfigure(0, weight=1)
# frm.columnconfigure("all", )

ttk.Label(frm, text="Glass IP").grid(column=0, row=0, sticky=tk.W)
entry = ttk.Entry(frm)
entry.grid(column=1, row=0, columnspan=2)
entry.insert(0, "192.168.1.20")
entry.bind('<FocusOut>', focus_out_ip)

# Video =====
vdb_frame = tkinter.LabelFrame(frm, text="Video", borderwidth=1, relief="solid", padx=10, pady=10)
vdb_frame.grid(column=0, row=2, columnspan=3, pady=10, sticky=tk.W + tk.E)  # Pad is outer
vdb_frame.columnconfigure(0, weight=2)
ttk.Label(vdb_frame, text="Tiles").grid(column=0, row=2, sticky=tk.W)
ttk.Label(vdb_frame, text="Overlay").grid(column=0, row=3, sticky=tk.W)

vdb_tiles_on = ttk.Button(vdb_frame, text="On", command=click_vdb_tiles_on)
vdb_tiles_on.grid(column=1, row=2, sticky=tk.W)
vdb_tiles_off = ttk.Button(vdb_frame, text="Off", command=click_vdb_tiles_off)
vdb_tiles_off.grid(column=2, row=2)
vdb_overlay_on = ttk.Button(vdb_frame, text="On", command=click_vdb_overlay_on)
vdb_overlay_on.grid(column=1, row=3)
vdb_overlay_off = ttk.Button(vdb_frame, text="Off", command=click_vdb_overlay_off)
vdb_overlay_off.grid(column=2, row=3)

# Info =====

vdb_overlay_off = ttk.Button(frm, text="System info", command=click_info)
vdb_overlay_off.grid(column=0, row=4)

# Output =====

text_output = tkinter.Text()
text_output.grid(column=5, row=0, rowspan=2, sticky=tk.NSEW)
text_output.insert(1.0, "Test text")

ttk.Button(frm, text="Run", command=run_chosen).grid(column=2, row=8)

# Exit =====
ttk.Button(frm, text="Quit", command=root.destroy).grid(column=2, row=10)

ip = entry.get()
l = ll.LlamaDevice(ip)
l.callback_ssh_timeout = ssh_timeout

w, h = frm.grid_size()

print(f"%w + %h")

# for s, widget in frm.children:
#     widget.configure(bg = 'red')

formatted = []

# Formatted - rethink
# combo_list = []
# for cmd in formatted:
#     combo_list.append(cmd['name'])

combo_list = glass.get_cmd_name_list()

pick = tk.StringVar()   # Not needed
combo_cmd = ttk.Combobox(frm, values=combo_list, textvariable=pick, postcommand=pick_chosen)

combo_cmd.grid(column=0, row=5, columnspan=3, sticky=tk.EW)
combo_cmd.current()

# Regenerate the cmds source if needed (e.g. inserting a new param)
glass.cmds_reserialise()

root.mainloop()
