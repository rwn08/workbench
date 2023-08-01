import os
import tkinter
import tkinter as tk
from tkinter import ttk

from logtools.ui.path_widget import PathWidget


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

    def tick(self, line):
        non_cr_line = line.replace('\n', '')
        print("Tick: " + non_cr_line)
        self.text_output.insert(tk.END, line)
        self.text_output.see(tk.END)
        self.text_output.update()

    def click_flash_llama(self):
        path = self.llama_folder.get_folder().replace('\n', '')
        image_name = self.list_llama_images.get(self.list_llama_images.curselection())
        print("Image name: " + path + " " + image_name)

        file_path = os.path.join(path, image_name)
        # FIXME
        result = self.llama.scp_upload(file_path, "/tmp", line_handler=self.tick)
        print("Done")
        print(result)

    def click_flash_cherry(self):
        # FIXME
        print("Not implemented")
        pass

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



        # TODO: Consider moving until the tab is selected - lazy population
        self.on_llama_path_changed(llama_path)
        self.on_cherry_path_changed(cherry_path)
