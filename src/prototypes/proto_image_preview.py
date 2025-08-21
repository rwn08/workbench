import os
import tkinter as tk
from functools import partial
from tkinter import filedialog, Label, ttk

import PIL
from PIL import Image, ImageTk

# Permit import from parent directory
import sys

from image_utils import create_checkerboard_image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from string_utils import file_size_to_string
from ui.file_folder_listbox import FileFolderListBox
from ui.path_widget import PathWidget


def convert_png_to_jpeg(file_path, quality=20):
    """
    Convert a PNG image to JPEG
    @param file_path:
    @param quality:
    @return:
    """
    # Open the PNG image
    png_image = Image.open(file_path)
    png_image = crop_to_opaque(png_image, alpha_threshold=240)

    # Convert the image to RGB mode
    rgb_image = png_image.convert('RGB')

    # Create the output file path by changing the extension to .jpeg
    output_file_path = os.path.splitext(file_path)[0] + '.jpg'

    # Save the image as JPEG
    rgb_image.save(output_file_path, "jpeg", quality=quality)

    return output_file_path


def convert_to_opaque(image, bk_rgb=(255, 255, 255)):
    """
    Convert an image to opaque by replacing transparent pixels with a solid color.
    @param image: the input image
    @param bk_rgb: RGB tuple for the background color
    """
    if image.mode != "RGBA":
        print("The image is not in RGBA mode")
        return image

    # Create a new image with the same size and a white background
    opaque_image = Image.new("RGBA", image.size, bk_rgb)

    # Paste the original image onto the new image, using the alpha channel as a mask
    opaque_image.alpha_composite(opaque_image, image)

    return opaque_image


def crop_to_opaque(image, alpha_threshold=128):
    """
    Crop an image to the outermost rectangle containing all opaque pixels.
    @param image: the input image
    @param alpha_threshold: Threshold for considering a pixel as opaque (0-255)
    """
    # image = Image.open(image_path).convert("RGBA")

    if image.mode != "RGBA":
        print("The image is not in RGBA mode")
        return image
    alpha = image.split()[3]  # Get the alpha channel

    # Create a binary mask where opaque pixels are 1 and transparent/semi-transparent are 0
    mask = alpha.point(lambda p: p > alpha_threshold and 255)

    # Get the bounding box of the non-zero regions in the mask
    bbox = mask.getbbox()
    result = None
    if bbox:
        result = image.crop(bbox)
    else:
        result = image
        # print("The image is fully transparent or semi-transparent")

    return result


def size_to_fit(image, size):
    """
    Resize an image to fit within a bounding box while maintaining the aspect ratio.
    @param image: the input image
    @param size: the bounding box size (width, height)
    @return: the resized image
    """
    width, height = image.size
    target_width, target_height = size

    # Calculate the aspect ratio of the image
    aspect_ratio = width / height

    # Calculate the aspect ratio of the target size
    target_aspect_ratio = target_width / target_height

    # Determine the scaling factor for width and height
    if aspect_ratio > target_aspect_ratio:
        # Fit to width
        new_width = target_width
        new_height = int(target_width / aspect_ratio)
    else:
        # Fit to height
        new_width = int(target_height * aspect_ratio)
        new_height = target_height

    # Resize the image
    resized_image = image.resize((new_width, new_height), Image.ANTIALIAS)

    return resized_image


def size_to_fill(image, size):
    """
    Resize an image to fill a bounding box while maintaining the aspect ratio.
    The image is resized to completely fill the box, cropping the excess.
    @param image: the input image
    @param size: the bounding box size (width, height)
    @return: the resized image
    """
    width, height = image.size
    target_width, target_height = size

    # Calculate the aspect ratio of the image
    aspect_ratio = width / height

    # Calculate the aspect ratio of the target size
    target_aspect_ratio = target_width / target_height

    # Determine the scaling factor for width and height
    if aspect_ratio > target_aspect_ratio:
        # Fill height
        new_width = int(target_height * aspect_ratio)
        new_height = target_height
    else:
        # Fill width
        new_width = target_width
        new_height = int(target_width / aspect_ratio)

    # Resize the image
    resized_image = image.resize((new_width, new_height), Image.ANTIALIAS)

    return resized_image


class ImageFileViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Image File Viewer")
        self.root.geometry("1024x800")

        self.folder_path = ""

        # Show the folder path at the top of the screen
        self.folder_path_select = PathWidget(root, text="Folder", on_changed=self.on_folder_selected)
        self.folder_path_select.pack(fill=tk.X, padx=10, pady=5)

        # Create a PanedWindow
        self.paned_window = ttk.PanedWindow(root, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Create left and right frames
        self.left_frame = ttk.Frame(self.paned_window, width=250)
        self.right_frame = ttk.Frame(self.paned_window)

        # Left frame is fixed width, but movable
        self.paned_window.add(self.left_frame)
        self.paned_window.add(self.right_frame, weight=1)

        # Create UI elements in the left frame
        self.file_listbox = FileFolderListBox(self.left_frame, width=1, folder_color='gray')
        self.file_listbox.pack(pady=10, fill=tk.BOTH, expand=True)
        self.file_listbox.bind('<<ListboxSelect>>', self.show_image_preview)
        self.file_listbox.set_on_folder_changed(self.on_folder_selected)

        self.convert_button_low = ttk.Button(self.left_frame, text="Convert to JPEG (q=20)",
                                             command=partial(self.click_convert_to_jpeg, quality=20))
        self.convert_button_low.pack(pady=5)
        self.convert_button_med = ttk.Button(self.left_frame, text="Convert to JPEG (q=40)",
                                             command=partial(self.click_convert_to_jpeg, quality=60))
        self.convert_button_med.pack(pady=5)
        self.convert_button_hi = ttk.Button(self.left_frame, text="Convert to JPEG (q=80)",
                                            command=partial(self.click_convert_to_jpeg, quality=80))
        self.convert_button_hi.pack(pady=5)
        self.open_folder_button = ttk.Button(self.left_frame, text="Open folder...", command=self.open_folder)
        self.open_folder_button.pack(pady=5)

        # Create UI elements in the right frame
        self.image_label = Label(self.right_frame)
        self.image_label.pack(pady=10, fill=tk.BOTH, expand=True)

        self.image_size_label = Label(self.right_frame, text="Image Size:")
        self.image_size_label.pack(pady=5)
        self.image_dimensions_label = Label(self.right_frame, text="Dimensions:")
        self.image_dimensions_label.pack(pady=5)

        # Hack - force start folder
        self.folder_path = "/Users/rwn08/Documents/images/"
        self.file_listbox.set_path(self.folder_path)
        self.list_image_files()

    def click_convert_to_jpeg(self, quality=20):
        """
        Convert the selected PNG image to JPEG with the specified quality. And update the file listbox.
        @param quality:
        @return:
        """
        selected_files = self.file_listbox.get_objects(self.file_listbox.curselection())
        if not selected_files:
            return
        image_path = os.path.join(self.file_listbox.path, selected_files[0])

        jpeg_path = convert_png_to_jpeg(image_path, quality=quality)
        self.list_image_files()
        self.file_listbox.select_clear(0, tk.END)

        idx = self.file_listbox.index_of_text(os.path.basename(jpeg_path))
        if idx != -1:
            self.file_listbox.select_set(idx)
        self.show_image_preview(None)

    def open_folder(self):
        folder_path = self.file_listbox.path
        print(f"Opening folder: {folder_path}")
        if os.path.isdir(folder_path):
            os.system("open '" + folder_path + "'")

    def browse_folder(self):
        self.folder_path = filedialog.askdirectory()
        print(f"Selected folder: {self.folder_path}")
        if self.folder_path:
            self.file_listbox.set_path(self.folder_path)

    def on_folder_selected(self, path):
        """
        Callback for when a folder is selected in the file listbox.
        Updates the folder label and lists image files.
        """
        self.folder_path = path
        self.folder_path_select.set_folder(self.folder_path)
        self.list_image_files()

    def list_image_files(self):
        return
        image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        files = [f for f in os.listdir(self.folder_path) if f.lower().endswith(image_extensions)]

        self.file_listbox.delete(0, tk.END)
        for file in files:
            self.file_listbox.insert(tk.END, file)

    def show_image_preview(self, event):
        selected_file = self.file_listbox.get_objects(self.file_listbox.curselection())
        if not selected_file:
            return
        image_path = os.path.join(self.file_listbox.path, selected_file[0])
        if os.path.isdir(image_path):
            return

        image = None
        try:
            if os.path.isfile(image_path):
                image = Image.open(image_path)
        except PIL.UnidentifiedImageError as e:
            print(e)
            return

        if image is None:
            print("Image not found or not a valid image file.")
            return
        image.thumbnail((400, 400))
        photo = ImageTk.PhotoImage(image)

        # Does the image have alpha channel?
        if image.mode == 'RGBA':
            print("Image has alpha channel, adding checks...")
            size = image.size
            checkered_bg = create_checkerboard_image(size)
            # Composite the image onto the checkered background
            image = Image.alpha_composite(checkered_bg, image)
            photo = ImageTk.PhotoImage(image)

        # Dunno why both these are needed, but it works
        self.image_label.config(image=photo)
        self.image_label.image = photo

        image_size = os.path.getsize(image_path)
        image_size_str = file_size_to_string(image_size)
        self.image_size_label.config(text=f"Image Size: {image_size_str}")
        self.image_dimensions_label.config(text=f"Dimensions: {image.width}x{image.height}")


if __name__ == "__main__":
    root = tk.Tk()
    viewer = ImageFileViewer(root)
    root.mainloop()
