import os
import tkinter as tk
from functools import partial
from tkinter import ttk, Listbox, scrolledtext

import string_utils
from async_flash_cherry import AsyncFlashCherry
from async_flash_llama import AsyncFlashLlama
from async_flash_rcu import AsyncFlashRcu
from async_flash_stem import AsyncFlashStem
from glassuisettings import GlassUiSettings
from .choice_button import ChoiceButton
from .property_sheet import PropertySheet
from .style_utils import UiPalette, STYLE_TOGGLE_BUTTON, STYLE_WARNING_BUTTON
from process_utils import process_command_neo
from .object_listbox import ScrollingObjectListBox
from .path_widget import PathWidget
from .selection_state_enable_list import SelectionStateEnableList
from .tk_utils import TkUtils
from .wbscrolledtext import WbScrolledText


class ImagesFrame(ttk.Frame):
    """
    The UI frame for Llama/Cherry images
    """

    def on_llama_path_changed(self, path):
        """
        Handler for changes to llama image path Entry field
        """
        self.on_path_changed(self.settings.LLAMA_IMAGE_PATH, path, self.list_llama_images)

    def on_cherry_path_changed(self, path):
        """
        Handler for changes to cherry image path Entry field
        """
        self.on_path_changed(self.settings.CHERRY_IMAGE_PATH, path, self.list_cherry_images)

    def on_rcu_path_changed(self, path):
        """
        Handler for changes to rcu image path Entry field
        """
        self.on_path_changed(self.settings.RCU_IMAGE_PATH, path, self.list_rcu_images)

    def on_path_changed(self, setting_name, path, output_list):
        """
        Generic handler for UI Entry input changed for a path
        """
        if not path:
            return
        print("Changed: " + path)

        self.settings.set(setting_name, path)
        self.refresh_images(path, output_list)

    def clear_output_window(self):
        self.text_output.delete(1.0, tk.END)
        self.text_output.update()

    def async_line_update(self, line, *args):
        """
        This is the callback fn for the image flash (async) functions as debug lines appear from STDOUT we echo them
        and try (crudely) to estimate progres.
        """
        non_cr_line = line.replace('\n', '')
        print(non_cr_line)
        self.text_output.insert(tk.END, line, *args)
        self.text_output.see(tk.END)
        self.text_output.update()

        # Fudge progress bar using known console output.
        # There's no way of quantifying progress other than 'reading' the output.
        if line.find("debug1") != -1:
            if self.progress_bar['value'] < 20:
                self.progress_bar['value'] += 1
            # This is a pause in the Glass ftp
            if line.find("debug1: Sending subsystem: sftp") != -1:
                self.text_output.insert(tk.END, "Please wait a couple of mins for upload to complete...\n", "highlight")
                self.text_output.see(tk.END)
                self.text_output.update()
        try:
            # LLAMA image
            # progress=2, error=0, percentage=53
            if line.find("percentage=") != -1:
                num = line.rsplit('=', 1)[1]
                val = int(num)
                self.progress_bar['value'] = 20 + (val * 0.75)
            # Cherry
            # [INFO:FlashApp.cc(21)] onStatusUpdate(UPDATE_STATUS_DOWNLOADING (3), 0.140187)
            if line.find("UPDATE_STATUS_DOWNLOADING") != -1:
                # Very crude - we'll split on '0.' then take the next 2 digits
                num = line.rsplit('0.', 1)[1][0:2]
                val = int(num)
                self.progress_bar['value'] = 20 + (val * 0.75)
        except:
            # Catch all errors (prob index errors from assumptions about debug lines).
            pass

    def click_flash_llama(self):
        """
        Flash the Llama
        """
        path = self.llama_folder.get_folder().replace('\n', '')
        selected = self.list_llama_images.get_selected()
        if not selected:  # Python empty list is false
            return

        image_name = selected[0]
        print("Image name: " + path + " " + image_name)

        self.thread_llama = AsyncFlashLlama(llama=self.llama, image_dir=path, image_name=image_name, io_delegate=self)
        self.thread_llama.start()

    def click_flash_cherry(self):
        """
        Flash the image to the Cherry
        """
        path = self.cherry_folder.get_folder().replace('\n', '')
        selected = self.list_cherry_images.get_selected()
        if not selected:  # Python empty list is false
            return

        image_name = selected[0]
        print("Image name: " + path + " " + image_name)

        self.thread_cherry = AsyncFlashCherry(llama=self.llama, image_dir=path, image_name=image_name, io_delegate=self)
        self.thread_cherry.start()

    def click_flash_rcu(self):
        path = self.rcu_folder.get_folder().replace('\n', '')
        selected = self.list_rcu_images.get_selected()
        if not selected:  # Python empty list is false
            return

        image_name = selected[0]
        print("Image name: " + path + " " + image_name)

        self.thread_rcu = AsyncFlashRcu(llama=self.llama, image_dir=path, image_name=image_name, io_delegate=self)
        self.thread_rcu.start()

    def click_flash_stem(self):
        path = self.prop_stem_endpoint.get_value()
        image_name = self.prop_stem_imagename.get_value()

        print("Image name: " + path + " " + image_name)

        self.thread_stem = AsyncFlashStem(llama=self.llama, image_dir=path, image_name=image_name, io_delegate=self)
        self.thread_stem.start()

    def click_stem_defaults(self):
        self.prop_stem_endpoint.set_value(
            "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/")
        self.prop_stem_imagename.set_value("VA100_1.2.1.bin")

    def click_stem_get_version(self):
        self.clear_output_window()
        result = self.llama.run_glass_command_by_alias("StemVersion", line_handler=self.async_line_update)
        text = result.get_text()
        if text.find("No such file") != -1:
            result = self.llama.run_glass_command_by_alias("StemVersionData", line_handler=self.async_line_update)
            text = result.get_text()

        self.async_line_update(text)

    def click_launch_stem_release_page(self):
        self.llama.run_glass_command_by_alias("StemReleasePage")

    def click_launch_omnia(self):
        self.llama.run_glass_command_by_alias("LaunchOmnia")

    def click_launch_rdk_portal(self):
        self.llama.run_glass_command_by_alias("LaunchRdkPortal")

    def click_launch_rdk_portal_g1_releases(self):
        self.llama.run_glass_command_by_alias("LaunchRdkPortalReleases")

    def click_launch_rdk_portal_g2_releases(self):
        self.llama.run_glass_command_by_alias("LaunchRdkPortalG2Releases")

    def click_launch_comcast_rcu(self):
        self.llama.run_glass_command_by_alias("LaunchComcastRcuReleases")

    def refresh_images(self, path, output_list):
        # If the PathWidget on_changed handler is called before the listbox is defined, we'll get a crash.
        if not output_list:
            return

        output_list.delete(0, tk.END)
        if os.path.exists(path):
            files = os.listdir(path)
            files.sort()
            for file in files:
                if os.path.isfile(os.path.join(path, file)):
                    output_list.insert(tk.END, file)

    def click_refresh_cherry_images(self):
        path = self.cherry_folder.get_folder()
        output_list = self.list_cherry_images
        self.refresh_images(path, output_list)

    def click_refresh_llama_images(self):
        path = self.llama_folder.get_folder()
        output_list = self.list_llama_images
        self.refresh_images(path, output_list)

    def click_refresh_rcu_images(self):
        path = self.rcu_folder.get_folder()
        output_list = self.list_rcu_images
        self.refresh_images(path, output_list)

    def selection_changed_llama(self, event):
        self.list_llama_state_list.auto_update_states()

    def selection_changed_cherry(self, event):
        self.list_cherry_state_list.auto_update_states()

    def selection_changed_rcu(self, event):
        self.list_rcu_state_list.auto_update_states()

    def tab_changed(self, event):
        num = str(event.widget.index(event.widget.select()))
        print("Tab changed:" + num)
        event.widget.update()
        self.update()
        event.widget.update_idletasks()  # This improves the tab NOT updating until pointer hover leaves this widget.

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.thread_stem = None
        self.thread_rcu = None
        self.thread_cherry = None
        self.thread_llama = None
        self.llama = llama
        self.settings = settings

        llama_path = settings.get(settings.LLAMA_IMAGE_PATH)
        cherry_path = settings.get(settings.CHERRY_IMAGE_PATH)
        rcu_path = settings.get(settings.RCU_IMAGE_PATH)

        tab_devices = ttk.Notebook(self, padding=10)
        tab_devices.bind("<<NotebookTabChanged>>", self.tab_changed)

        frm_llama = ttk.Frame(tab_devices)
        frm_cherry = ttk.Frame(tab_devices)
        frm_rcu = ttk.Frame(tab_devices)
        frm_stem = ttk.Frame(tab_devices)

        tab_devices.add(frm_llama, text="Glass")
        tab_devices.add(frm_cherry, text="Live")
        tab_devices.add(frm_rcu, text="Remote")
        tab_devices.add(frm_stem, text="Stem")

        button_style = STYLE_TOGGLE_BUTTON
        pal: UiPalette = TkUtils.get_default_palette()

        # Ensure we hve defined this attributes before any of the PathWidget on changed handlers are called.
        self.list_llama_images = None
        self.list_cherry_images = None
        self.list_rcu_images = None

        # Llama =====================
        self.llama_folder = PathWidget(frm_llama, text="Glass images path:", path=llama_path,
                                       on_changed=self.on_llama_path_changed)
        self.llama_folder.pack(side=tk.TOP, fill='x')

        self.list_llama_images = ScrollingObjectListBox(frm_llama, width=60, selectmode=tk.SINGLE)
        self.list_llama_images.pack(side=tk.TOP, fill=tk.X, expand=True, pady=10)
        button_flash_llama = ttk.Button(frm_llama, text="Flash", command=self.click_flash_llama, default="active",
                                        style=button_style)
        button_flash_llama.pack(side=tk.TOP)

        # Buttons that need to gray-out if there aren't items selected
        self.list_llama_state_list = SelectionStateEnableList(self.list_llama_images)
        self.list_llama_state_list.add(button_flash_llama, ">0")
        self.list_llama_images.bind('<<ListboxSelect>>', self.selection_changed_llama)
        self.selection_changed_llama(event=None)

        button_refresh_llama__images = ttk.Button(frm_llama, text="Refresh", command=self.click_refresh_llama_images)
        button_refresh_llama__images.pack(side=tk.LEFT)

        portal_choices = {
            "ALL": partial(self.click_launch_rdk_portal),
            "Glass UK Releases": partial(self.click_launch_rdk_portal_g1_releases),
            "Glass v2 UK Releases": partial(self.click_launch_rdk_portal_g2_releases),
        }
        choice_portal = ChoiceButton(frm_llama, prompt="Launch RDK Portal", entries=portal_choices, button_prompt="Go")
        choice_portal.pack(side=tk.LEFT, padx=(50, 0))

        # Cherry ====================
        self.cherry_folder = PathWidget(frm_cherry, text="Cherry images path:", path=cherry_path,
                                        on_changed=self.on_cherry_path_changed)
        self.cherry_folder.pack(side=tk.TOP, fill='x')

        self.list_cherry_images = ScrollingObjectListBox(frm_cherry, width=60)
        self.list_cherry_images.pack(side=tk.TOP, fill=tk.X, expand=True, pady=10)

        button_flash_cherry = ttk.Button(frm_cherry, text="Flash", command=self.click_flash_cherry, default="active",
                                         style=button_style)
        button_flash_cherry.pack(side=tk.TOP)

        # Buttons that need to gray-out if there aren't items selected
        self.list_cherry_state_list = SelectionStateEnableList(self.list_cherry_images)
        self.list_cherry_state_list.add(button_flash_cherry, ">0")
        self.list_cherry_images.bind('<<ListboxSelect>>', self.selection_changed_cherry)
        self.selection_changed_cherry(event=None)

        button_refresh_cherry_images = ttk.Button(frm_cherry, text="Refresh", command=self.click_refresh_cherry_images)
        button_refresh_cherry_images.pack(side=tk.LEFT)

        button_omnia = ttk.Button(frm_cherry, text="Launch Omnia", command=self.click_launch_omnia)
        button_omnia.pack(side=tk.LEFT, padx=10)

        # RCU =======================
        self.rcu_folder = PathWidget(frm_rcu, text="RCU images path:", path=rcu_path,
                                     on_changed=self.on_rcu_path_changed)
        self.rcu_folder.pack(side=tk.TOP, fill='x')

        self.list_rcu_images = ScrollingObjectListBox(frm_rcu, width=60)
        self.list_rcu_images.pack(side=tk.TOP, fill=tk.X, expand=True, pady=10)

        button_flash_rcu = ttk.Button(frm_rcu, text="Flash", command=self.click_flash_rcu, default="active",
                                      style=button_style)
        button_flash_rcu.pack(side=tk.TOP)

        # Buttons that need to gray-out if there aren't items selected
        self.list_rcu_state_list = SelectionStateEnableList(self.list_rcu_images)
        self.list_rcu_state_list.add(button_flash_rcu, ">0")
        self.list_rcu_images.bind('<<ListboxSelect>>', self.selection_changed_rcu)
        self.selection_changed_rcu(event=None)

        button_refresh_rcu_images = ttk.Button(frm_rcu, text="Refresh", command=self.click_refresh_rcu_images)
        button_refresh_rcu_images.pack(side=tk.LEFT)

        button_comcast_rcu = ttk.Button(frm_rcu, text="Launch Comcast RCU image search",
                                        command=self.click_launch_comcast_rcu)
        button_comcast_rcu.pack(side=tk.LEFT, padx=10)

        # STEM =======================

        stem_warning = ttk.Label(frm_stem,
                                 text="STEM device updates are experimental. The current implementation works, but gives very little feedback on progress or results.",
                                 foreground=pal.label_highlight)
        stem_warning.pack(side=tk.TOP, pady=10)

        prop = PropertySheet(frm_stem)
        prop.pack(side=tk.TOP, fill=tk.BOTH)

        self.prop_stem_endpoint = prop.add_entry("SWDownload endpoint",
                                                 "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/",
                                                 v_space=10)
        self.prop_stem_imagename = prop.add_entry("Image filename", "VA100_1.2.1.bin", v_space=5)

        button_stem_defaults = ttk.Button(frm_stem, text="Reset to defaults", command=self.click_stem_defaults,
                                          style=button_style)
        button_stem_defaults.pack(side=tk.TOP, anchor=tk.NE)

        button_stem_launch_release_page = ttk.Button(frm_stem, text="Launch STEM release page",
                                                     command=self.click_launch_stem_release_page, style=button_style)
        button_stem_launch_release_page.pack(side=tk.TOP, anchor=tk.NE)

        button_stem_get_ver = ttk.Button(frm_stem, text="Read STEM version", command=self.click_stem_get_version,
                                         style=button_style)
        button_stem_get_ver.pack(side=tk.BOTTOM, anchor=tk.NW)

        button_flash_stem = ttk.Button(frm_stem, text="Flash", command=self.click_flash_stem, default="active",
                                       style=button_style)
        button_flash_stem.pack(side=tk.TOP)

        # END - tabs
        tab_devices.pack(side=tk.TOP)

        self.lb_p_warning = ttk.Label(self,
                                      text="Flashing images ONLY supports updating from a 'U' build. If your device is on a 'P' build you need the RDK Portal or Omnia.",
                                      foreground=pal.label_highlight)
        self.lb_p_warning.pack(side=tk.TOP, pady=10)

        self.text_output = WbScrolledText(self, wrap="word", height=5)
        self.text_output.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # background, bgstipple, borderwidth, elide, fgstipple, font, foreground, justify,
        # lmargin1, lmargin2, offset, overstrike, relief, rmargin, spacing1, spacing2, spacing3,
        # tabs, tabstyle, underline, and wrap
        # self.text_output.tag_configure('highlight', background='yellow', font='TkFixedFont', relief='raised')

        # Apply standard styles to text box
        TkUtils.default_text_styles(self.text_output)

        # TEST highlight state
        # self.async_line_update("Plain\n")
        # self.async_line_update("Highlighted\n", 'highlight')

        self.progress_bar = ttk.Progressbar(
            self,
            orient='horizontal',
            mode='determinate',
            length=280
        )
        self.progress_bar.pack(side=tk.TOP)

        # Lazily update only when the tab is selected.
        self.bind("<Visibility>", self.on_visibility)

    def on_visibility(self, event):
        print("Images frame - Visible")
        llama_path = self.settings.get(self.settings.LLAMA_IMAGE_PATH)
        cherry_path = self.settings.get(self.settings.CHERRY_IMAGE_PATH)

        # Lazy population
        self.on_llama_path_changed(llama_path)
        self.on_cherry_path_changed(cherry_path)
