import os
from functools import partial

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTabWidget)

import string_utils
from async_flash_cherry import AsyncFlashCherry
from async_flash_llama import AsyncFlashLlama
from async_flash_rcu import AsyncFlashRcu
from async_flash_stem import AsyncFlashStem
from glassuisettings import GlassUiSettings
from .choice_button import ChoiceButton
from .progress_bar import WbProgressBar
from .property_sheet import PropertySheet
from .style_utils import UiPalette, STYLE_TOGGLE_BUTTON, apply_style
from .object_listbox import ObjectListBox
from .path_widget import PathWidget
from .selection_state_enable_list import SelectionStateEnableList
from .ui_utils import UiUtils
from .wbscrolledtext import WbScrolledText


class ImagesFrame(QWidget):
    """
    The UI frame for Llama/Cherry images
    """
    # Output may be requested from the flash worker threads - signals marshal onto the GUI thread.
    line_received = Signal(str, str)
    clear_requested = Signal()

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
        self.clear_requested.emit()

    def async_line_update(self, line, *args):
        """
        Callback fn for the image flash (async, on worker threads) functions. As debug lines appear from STDOUT we
        echo them and try (crudely) to estimate progress.
        """
        print(line.replace('\n', ''))
        self.line_received.emit(line, args[0] if args else "")

        # Fudge progress bar using known console output.
        # There's no way of quantifying progress other than 'reading' the output.
        if line.find("debug1") != -1:
            if self.progress_bar['value'] < 20:
                self.progress_bar['value'] += 1
            # This is a pause in the Glass ftp
            if line.find("debug1: Sending subsystem: sftp") != -1:
                self.line_received.emit("Please wait a couple of mins for upload to complete...\n", "highlight")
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
        except Exception:
            # Catch all errors (prob index errors from assumptions about debug lines).
            pass

    def _append_output(self, line, tag):
        self.text_output.append_text(line, tag or None)
        self.text_output.see_end()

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
        if output_list is None:
            return

        output_list.empty()
        if os.path.exists(path):
            files = os.listdir(path)
            files.sort()
            for file in files:
                if os.path.isfile(os.path.join(path, file)):
                    output_list.add_object(file)

    def click_refresh_cherry_images(self):
        self.refresh_images(self.cherry_folder.get_folder(), self.list_cherry_images)

    def click_refresh_llama_images(self):
        self.refresh_images(self.llama_folder.get_folder(), self.list_llama_images)

    def click_refresh_rcu_images(self):
        self.refresh_images(self.rcu_folder.get_folder(), self.list_rcu_images)

    def _build_image_tab(self, tab_widget, title, folder_label, path, on_changed, on_flash, single=False,
                         extra_buttons=()):
        """ Builds a Glass/Live/Remote images tab - returns (folder, list, state_list, refresh_button_layout) """
        page = QWidget()
        layout = QVBoxLayout(page)
        folder = PathWidget(text=folder_label, path=path, on_changed=on_changed)
        layout.addWidget(folder)
        lst = ObjectListBox(multi_select=not single)
        lst.setMinimumHeight(120)
        layout.addWidget(lst, 1)
        flash = QPushButton("Flash")
        flash.setDefault(True)
        apply_style(flash, STYLE_TOGGLE_BUTTON)
        flash.clicked.connect(on_flash)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(flash)
        row.addStretch(1)
        layout.addLayout(row)

        state_list = SelectionStateEnableList(lst)
        state_list.add(flash, ">0")
        lst.itemSelectionChanged.connect(state_list.auto_update_states)
        state_list.auto_update_states()

        buttons = QHBoxLayout()
        refresh = QPushButton("Refresh")
        buttons.addWidget(refresh)
        for w in extra_buttons:
            buttons.addWidget(w)
        buttons.addStretch(1)
        layout.addLayout(buttons)
        tab_widget.addTab(page, title)
        return folder, lst, state_list, refresh

    def __init__(self, parent, llama, settings):
        super().__init__(parent)
        self.thread_stem = None
        self.thread_rcu = None
        self.thread_cherry = None
        self.thread_llama = None
        self.llama = llama
        self.settings = settings

        llama_path = settings.get(settings.LLAMA_IMAGE_PATH)
        cherry_path = settings.get(settings.CHERRY_IMAGE_PATH)
        rcu_path = settings.get(settings.RCU_IMAGE_PATH)

        pal: UiPalette = UiUtils.get_default_palette()

        # Ensure we have defined these attributes before any of the PathWidget on changed handlers are called.
        self.list_llama_images = None
        self.list_cherry_images = None
        self.list_rcu_images = None

        outer = QVBoxLayout(self)
        tab_devices = QTabWidget()
        outer.addWidget(tab_devices)

        # Llama =====================
        portal_choices = {
            "ALL": partial(self.click_launch_rdk_portal),
            "Glass UK Releases": partial(self.click_launch_rdk_portal_g1_releases),
            "Glass v2 UK Releases": partial(self.click_launch_rdk_portal_g2_releases),
        }
        choice_portal = ChoiceButton(prompt="Launch RDK Portal", entries=portal_choices, button_prompt="Go")
        (self.llama_folder, self.list_llama_images, self.list_llama_state_list, bt_refresh) = self._build_image_tab(
            tab_devices, "Glass", "Glass images path:", llama_path, self.on_llama_path_changed,
            self.click_flash_llama, single=True, extra_buttons=[choice_portal])
        bt_refresh.clicked.connect(self.click_refresh_llama_images)

        # Cherry ====================
        button_omnia = QPushButton("Launch Omnia")
        button_omnia.clicked.connect(self.click_launch_omnia)
        (self.cherry_folder, self.list_cherry_images, self.list_cherry_state_list, bt_refresh) = self._build_image_tab(
            tab_devices, "Live", "Cherry images path:", cherry_path, self.on_cherry_path_changed,
            self.click_flash_cherry, extra_buttons=[button_omnia])
        bt_refresh.clicked.connect(self.click_refresh_cherry_images)

        # RCU =======================
        button_comcast_rcu = QPushButton("Launch Comcast RCU image search")
        button_comcast_rcu.clicked.connect(self.click_launch_comcast_rcu)
        (self.rcu_folder, self.list_rcu_images, self.list_rcu_state_list, bt_refresh) = self._build_image_tab(
            tab_devices, "Remote", "RCU images path:", rcu_path, self.on_rcu_path_changed,
            self.click_flash_rcu, extra_buttons=[button_comcast_rcu])
        bt_refresh.clicked.connect(self.click_refresh_rcu_images)

        # STEM =======================
        frm_stem = QWidget()
        stem_layout = QVBoxLayout(frm_stem)
        stem_warning = QLabel("STEM device updates are experimental. The current implementation works, but gives "
                              "very little feedback on progress or results.")
        stem_warning.setWordWrap(True)
        stem_warning.setStyleSheet(f"color: {pal.label_highlight};")
        stem_layout.addWidget(stem_warning)

        prop = PropertySheet(frm_stem)
        stem_layout.addWidget(prop)
        self.prop_stem_endpoint = prop.add_entry(
            "SWDownload endpoint", "https://ssr.xdp.eu-1.xcal.tv/cgi-bin/sky-sign-redirect.pl?partnerid=sky-uk&F=stb_cdl/",
            v_space=10)
        self.prop_stem_imagename = prop.add_entry("Image filename", "VA100_1.2.1.bin", v_space=5)

        row = QHBoxLayout()
        button_stem_get_ver = QPushButton("Read STEM version")
        button_stem_get_ver.clicked.connect(self.click_stem_get_version)
        row.addWidget(button_stem_get_ver)
        row.addStretch(1)
        button_stem_launch_release_page = QPushButton("Launch STEM release page")
        button_stem_launch_release_page.clicked.connect(self.click_launch_stem_release_page)
        row.addWidget(button_stem_launch_release_page)
        button_stem_defaults = QPushButton("Reset to defaults")
        button_stem_defaults.clicked.connect(self.click_stem_defaults)
        row.addWidget(button_stem_defaults)
        stem_layout.addLayout(row)
        button_flash_stem = QPushButton("Flash")
        button_flash_stem.setDefault(True)
        button_flash_stem.clicked.connect(self.click_flash_stem)
        stem_layout.addWidget(button_flash_stem)
        stem_layout.addStretch(1)
        tab_devices.addTab(frm_stem, "Stem")

        # END - tabs
        self.lb_p_warning = QLabel("Flashing images ONLY supports updating from a 'U' build. If your device is on a "
                                   "'P' build you need the RDK Portal or Omnia.")
        self.lb_p_warning.setWordWrap(True)
        self.lb_p_warning.setStyleSheet(f"color: {pal.label_highlight};")
        outer.addWidget(self.lb_p_warning)

        self.text_output = WbScrolledText(self, wrap=True, height_lines=5, read_only=True)
        UiUtils.default_text_styles(self.text_output)
        outer.addWidget(self.text_output, 1)

        self.progress_bar = WbProgressBar(self)
        outer.addWidget(self.progress_bar)

        self.line_received.connect(self._append_output)
        self.clear_requested.connect(self.text_output.clear_text)

    def showEvent(self, event):
        super().showEvent(event)
        # Lazily update only when the tab is shown.
        self.on_llama_path_changed(self.settings.get(self.settings.LLAMA_IMAGE_PATH))
        self.on_cherry_path_changed(self.settings.get(self.settings.CHERRY_IMAGE_PATH))
