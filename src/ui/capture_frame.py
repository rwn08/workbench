import datetime
import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import ImageTk, Image

import file_utils
from .selection_state_enable_list import SelectionStateEnableList
from .style_utils import UiPalette, STYLE_WARNING_BUTTON
from .object_listbox import ObjectListBox, ScrollingObjectListBox
from .file_folder_listbox import FileFolderListBox
from .path_widget import PathWidget
from .tk_utils import TkUtils
from .tooltip import Tooltip


class CaptureFrame(ttk.Frame):
    """
    The UI frame for screen grab
    """

    def on_capture_path_changed(self, path):
        """
        Handler for changes to capture screen path Entry field
        """
        self.on_path_changed(self.settings.SCREEN_CAPTURE_PATH, path, self.list_files)

    def on_path_changed(self, setting_name, path, output_list):
        """
        Generic handler for UI Entry input changed for a path
        """
        print("Changed: " + path)
        if len(path) == 0:
            return

        self.settings.set(setting_name, path)
        self.refresh_capture_files_list(path, output_list)

    def find_next_file_sequence_number(self, folder_path, name_prefix, ext):
        """
        4 digit sequence number that isn't already a filename
        screen_shot_0004.png
        """
        num = format(self.sequence_number, "04")
        full_name = name_prefix + num + ext
        test_path = os.path.join(folder_path, full_name)
        if os.path.exists(test_path):
            self.sequence_number += 1
            return self.find_next_file_sequence_number(folder_path, name_prefix, ext)
        else:
            return full_name

    def generate_image_name(self, folder):
        """
        Create a file name appropriate to the selected naming convention
        """
        image_name = self.capture_prefix.get()

        post = self.capture_postfix.get()

        if post == 4:
            return self.find_next_file_sequence_number(folder, image_name, ".png")
        elif post == 2:
            image_name += datetime.datetime.now().strftime("%Y%m%d_%H-%M-%S")
        elif post == 3:
            image_name += datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d_%H-%M-%S")

        image_name += ".png"

        return image_name

    def click_capture_screen(self):
        """
        Capture the screenshot
        """
        path = self.image_capture_folder.get_folder().replace('\n', '')
        os.makedirs(path, exist_ok=True)

        image_name = self.generate_image_name(path)
        print("Image name: " + path + " > " + image_name)

        result = self.llama.capture_screenshot(path, image_name)
        if result.is_success():
            file_path = result.get_text()
            if file_path:
                self.click_refresh_screen_captures(image_name)
        else:
            messagebox.showwarning("Error", "Failed to capture screen.\n\n" + result.get_error_text())

    def click_capture_live(self):
        """
        Capture the screenshot
        https://developer.android.com/tools/adb#screencap
        """
        path = self.image_capture_folder.get_folder().replace('\n', '')
        os.makedirs(path, exist_ok=True)

        image_name = self.generate_image_name(path)
        print("Image name: " + path + " > " + image_name)
        result = self.llama.ensure_adb_connected()
        if result.is_success():
            result = self.llama.capture_live(path, image_name)
            if result.is_success():
                file_path = result.get_text()
                if file_path:
                    self.click_refresh_screen_captures(image_name)
            else:
                messagebox.showwarning("Error", "Failed to capture live screen.\n\n" + result.get_error_text())
        else:
            messagebox.showwarning("Error",
                                   "Failed to capture live screen. Adb could not connect.\n\n" + result.get_error_text())

    def click_delete_selected(self):
        selection = self.list_files.get_selected()
        dir_path = self.image_capture_folder.get_folder().replace('\n', '')
        output_list = self.list_files

        if selection:
            for name in selection:
                file_path = os.path.join(dir_path, name)
                if os.path.exists(file_path):
                    os.remove(file_path)
            self.click_refresh_screen_captures()
            output_list.select_clear(0, tk.END)
            self.selection_changed(None)

    def refresh_capture_files_list(self, path, output_list):
        """
        Clear and rebuild the list of files
        """
        self.list_files.set_path(path)
        return

    def list_files_on_folder_changed(self, path):
        """
        Handler for changes to the folder path in the listbox
        """
        self.image_capture_folder.set_folder(path)

    def click_open_folder(self):
        """
        Open folder button to start Explorer/Finder in the logs folder.

        Some documentation here, but startfile is Windows only.
        https://docs.python.org/3.6/library/os.html#os.startfile
        os.startfile(path, None)  # Ouch Windows ONLY!
        """
        print("click_open_folder  ")
        path = self.image_capture_folder.get_folder()
        os.system("open " + path)

    def click_refresh_screen_captures(self, select_item=None):
        """
        Refreshes the list of captures, ensuring the selected item remains selected
        """
        path = self.image_capture_folder.get_folder()
        output_list = self.list_files
        self.refresh_capture_files_list(path, output_list)
        if select_item:
            i = output_list.index_of_text(select_item)
            if i > -1:
                output_list.select_clear(0, tk.END)
                output_list.select_set(i, i)
                self.selection_changed(None)

    def image_size_to_fit(self, img: Image, w, h):
        """
        Shrink to fit maintaining aspect ratio
        """
        (iw, ih) = img.size

        out_w = iw
        out_h = ih

        if iw > w or ih > h:
            target_ratio = w / h  # Smaller is more vertical
            source_ratio = iw / ih
            if target_ratio < source_ratio:
                # fit width
                delta = w / iw
                out_w = w
                out_h = int(ih * delta)
            else:
                delta = h / ih
                out_w = int(iw * delta)
                out_h = h

        return img.resize((out_w, out_h))

    def selection_changed(self, event):
        print("capture selection changed: " + str(event))
        selection = self.list_files.get_selected()

        if len(selection) == 1:
            name = selection[0]
            path = self.image_capture_folder.get_folder().replace('\n', '')

            file_path = os.path.join(path, name)
            try:
                img = Image.open(file_path)
                canvas_w = self.canvas.winfo_width()
                canvas_h = self.canvas.winfo_height()
                print("Canvas: " + str(canvas_w) + ", " + str(canvas_h))

                img = self.image_size_to_fit(img, canvas_w, canvas_h)
                # img = img.resize((600, 300))
                self.image = ImageTk.PhotoImage(img)
                self.canvas.create_image(0, 0, anchor=tk.NW, image=self.image)
            except BaseException as err:
                print(err)
        else:
            self.canvas.delete("all")

        self.button_enable_list.auto_update_states()

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings
        self.image = None

        self.sequence_number = 0
        capture_path = settings.get(settings.SCREEN_CAPTURE_PATH, default="")

        pane = ttk.Panedwindow(self, orient=tk.VERTICAL)
        pane.pack()

        frm_left = ttk.Frame(pane)
        frm_left.pack(side=tk.LEFT)

        self.image_capture_folder = PathWidget(frm_left, text="Save capture path:", path=capture_path,
                                               on_changed=self.on_capture_path_changed)
        self.image_capture_folder.pack(side=tk.TOP, fill='x')

        # https://stackoverflow.com/questions/10048609/how-to-keep-selections-highlighted-in-a-tkinter-listbox
        self.list_files = FileFolderListBox(frm_left, width=70, height=20, folder_color="gray", exportselection=False,
                                            selectmode=tk.EXTENDED)
        self.list_files.pack(side=tk.TOP, fill=tk.X, expand=True, pady=10)
        self.list_files.bind('<<ListboxSelect>>', self.selection_changed)
        self.list_files.set_on_folder_changed(self.list_files_on_folder_changed)

        warning_style = STYLE_WARNING_BUTTON
        pal: UiPalette = TkUtils.get_default_palette()

        frm_file_actions = ttk.Frame(frm_left)
        frm_file_actions.pack(side=tk.TOP, pady=(0, 10))
        bt_delete = ttk.Button(frm_file_actions, text="Delete", command=self.click_delete_selected, style=warning_style)
        bt_delete.pack(side=tk.LEFT, padx=50)

        button_captured_images = ttk.Button(frm_file_actions, text="Refresh",
                                            command=self.click_refresh_screen_captures)
        button_captured_images.pack(side=tk.LEFT)

        open_folder = ttk.Button(frm_file_actions, text="Open folder...", command=self.click_open_folder)
        open_folder.pack(side=tk.RIGHT, padx=50)

        frm_autoname = ttk.LabelFrame(frm_left, text="Capture Filename", padding=10)
        frm_autoname.pack(fill=tk.X)
        lb_prefix = ttk.Label(frm_autoname, text="Prefix")
        lb_prefix.pack(side=tk.LEFT, anchor=tk.NW)
        self.capture_prefix = tk.StringVar(value="screenshot_")
        self.name_prefix = ttk.Entry(frm_autoname, width=40, textvariable=self.capture_prefix)
        self.name_prefix.pack(side=tk.LEFT, padx=10)
        lb_postfix = ttk.LabelFrame(frm_autoname, text="Postfix", padding=10)
        lb_postfix.pack(side=tk.TOP, fill=tk.X)
        self.capture_postfix = tk.IntVar()
        rd_none = ttk.Radiobutton(lb_postfix, text="None", variable=self.capture_postfix, value=1)
        rd_date_prompt = ttk.Label(lb_postfix, text="Date Time YYYYMMDD_hh-mm-ss")
        rd_date_local = ttk.Radiobutton(lb_postfix, text="Local time", variable=self.capture_postfix,
                                        value=2)
        rd_date_utc = ttk.Radiobutton(lb_postfix, text="GMT/UTC 'log' time", variable=self.capture_postfix,
                                      value=3)
        rd_seq = ttk.Radiobutton(lb_postfix, text="Sequence", variable=self.capture_postfix, value=4)
        rd_none.pack(side=tk.TOP, fill=tk.X)
        rd_date_prompt.pack(side=tk.TOP, padx=20, fill=tk.X)
        rd_date_local.pack(side=tk.TOP, padx=20, fill=tk.X)
        rd_date_utc.pack(side=tk.TOP, padx=20, fill=tk.X)
        rd_seq.pack(side=tk.TOP, fill=tk.X)
        self.capture_postfix.set(2)
        button_capture_screen = ttk.Button(frm_left, text="Capture Screen", command=self.click_capture_screen,
                                           default="active")
        button_capture_screen.pack(side=tk.RIGHT, pady=10)
        button_capture_cherry = ttk.Button(frm_left, text="Capture Live", command=self.click_capture_live)
        button_capture_cherry.pack(side=tk.RIGHT, padx=10, pady=10)
        Tooltip(button_capture_cherry,
                text="Captures the Live device screen. This is implemented via ADB as such it works regardless of Casting or whether Glass is watching HDMI input.")

        frm_right = ttk.Frame(pane)
        frm_right.pack(side=tk.LEFT, padx=10)
        self.canvas = tk.Canvas(frm_right, width=600, height=300)
        self.canvas.pack()
        self.lb_status = ttk.Label(frm_right, text="NOTE: Captures do NOT include Sky Live or video sources (only OSD)",
                                   foreground=pal.label_highlight)
        self.lb_status.pack(side=tk.TOP, anchor=tk.NW, padx=10, pady=10)

        # Lazily update only when the tab is selected.
        self.bind("<Visibility>", self.on_visibility)

        self.button_enable_list = SelectionStateEnableList(self.list_files)
        self.button_enable_list.add(bt_delete, ">0")
        self.button_enable_list.auto_update_states()

    def on_visibility(self, event):
        print("Capture frame - Visible")
        capture_path = self.settings.get(self.settings.SCREEN_CAPTURE_PATH, default="")

        # Lazy population
        self.on_capture_path_changed(capture_path)
