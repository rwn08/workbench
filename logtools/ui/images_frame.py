import os
import tkinter
import tkinter as tk
from tkinter import ttk

from .path_widget import PathWidget
from llama_device import myrun

class ImagesFrame(ttk.Frame):

    def on_llama_path_changed(self, path):
        self.on_path_changed(self.settings.LLAMA_IMAGE_PATH, path, self.list_llama_images)

    def on_cherry_path_changed(self, path):
        self.on_path_changed(self.settings.CHERRY_IMAGE_PATH, path, self.list_cherry_images)

    def on_path_changed(self, setting_name, path, output_list):
        print("Changed: " + path)
        if len(path) == 0:
            return
        # TODO: Test
        self.settings.set(setting_name, path)
        if os.path.exists(path):
            files = os.listdir(path)
            files.sort()
            output_list.delete(0, tk.END)
            for file in files:
                output_list.insert(tk.END, file)

    def async_line_update(self, line):
        non_cr_line = line.replace('\n', '')
        print(non_cr_line)
        self.text_output.insert(tk.END, line)
        self.text_output.see(tk.END)
        self.text_output.update()

        # HACK: fudge progress bar
        if line.find("debug1") != -1:
            if self.progress_bar['value'] < 20:
                self.progress_bar['value'] += 1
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
        path = self.llama_folder.get_folder().replace('\n', '')
        selected = self.list_llama_images.curselection()
        if not selected:
            return

        image_name = self.list_llama_images.get(selected)
        print("Image name: " + path + " " + image_name)

        file_path = os.path.join(path, image_name)

        result = self.llama.scp_upload(file_path, "/tmp", line_handler=self.async_line_update)

        # TODO: Robust handling of output - detect errors, don't block UI thread

        # FlashApp /tmp $LLAMA_IMAGE
        result = self.llama.post_ssh_command_line_callback('FlashApp /tmp ' + image_name, line_handler=self.async_line_update)
        if result.find("Image flashing completed successfully") != -1:
            self.progress_bar['value'] = 100
            result = self.llama.restart()
            self.async_line_update("OK\nGlass rebooting...")
        else:
            self.progress_bar['value'] = 0
            self.async_line_update("Flash failed.")

        print("Done")
        print(result)

    def click_flash_cherry(self):
        path = self.cherry_folder.get_folder().replace('\n', '')
        selected = self.list_cherry_images.curselection()
        if not selected:
            return

        image_name = self.list_cherry_images.get(selected)
        print("Image name: " + path + " " + image_name)

        file_path = os.path.join(path, image_name)

        # 'adb push $CHERRY_IMAGE /mnt/CDL/SKVC11LER_ota.bin'
        result = myrun(['adb', 'push', '-p', file_path, "/mnt/CDL/SKVC11LER_ota.bin"], line_handler=self.async_line_update)

        # TODO: Robust handling of output - detect errors - don't block UI thread

        # 'adb shell "FlashApp"'
        result = myrun(['adb', 'shell', '"FlashApp"'], line_handler=self.async_line_update)
        if result.find("Successfully updated the OTA Image") != -1:
            self.progress_bar['value'] = 100
            result = myrun(['adb', 'reboot'], line_handler=self.async_line_update)
            self.async_line_update("OK\nCherry rebooting...")
        else:
            self.progress_bar['value'] = 0
            self.async_line_update("Flash failed.")

        print("Done")
        print(result)

    def __init__(self, parent, llama, settings):
        super().__init__(parent, borderwidth=1, padding=10)
        self.llama = llama
        self.settings = settings

        llama_path = settings.get(settings.LLAMA_IMAGE_PATH, default="")
        cherry_path = settings.get(settings.CHERRY_IMAGE_PATH, default="")

        tab_devices = ttk.Notebook(self, padding=10)

        frm_llama = ttk.Frame(tab_devices)
        frm_cherry = ttk.Frame(tab_devices)

        tab_devices.add(frm_llama, text="Glass")
        tab_devices.add(frm_cherry, text="Live")

        # Llama
        self.llama_folder = PathWidget(frm_llama, text="Glass images path:", path=llama_path, on_changed=self.on_llama_path_changed)
        self.llama_folder.pack(side=tk.TOP, fill='x')

        self.list_llama_images = tk.Listbox(frm_llama, width=60)
        self.list_llama_images.pack(side=tk.TOP)

        button_flash_llama = ttk.Button(frm_llama, text="Flash", command=self.click_flash_llama)
        button_flash_llama.pack(side=tk.TOP)

        # Cherry
        self.cherry_folder = PathWidget(frm_cherry, text="Cherry images path:", path=cherry_path, on_changed=self.on_cherry_path_changed)
        self.cherry_folder.pack(side=tk.TOP, fill='x')

        self.list_cherry_images = tk.Listbox(frm_cherry, width=60)
        self.list_cherry_images.pack(side=tk.TOP)

        button_flash_cherry = ttk.Button(frm_cherry, text="Flash", command=self.click_flash_cherry)
        button_flash_cherry.pack(side=tk.TOP)

        tab_devices.pack(side=tk.TOP)

        self.text_output = tk.Text(self, height=5)
        self.text_output.pack(side=tk.TOP)

        self.progress_bar = ttk.Progressbar(
            self,
            orient='horizontal',
            mode='determinate',
            length=280
        )
        self.progress_bar.pack(side=tk.TOP)

        # TODO: Consider moving until the tab is selected - lazy population
        self.on_llama_path_changed(llama_path)
        self.on_cherry_path_changed(cherry_path)
