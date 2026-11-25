import os
from functools import partial

import PIL
from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QPushButton, QLabel)

# Permit import from parent directory
import sys

from image_utils import create_checkerboard_image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from string_utils import file_size_to_string
from ui.file_folder_listbox import FileFolderListBox
from ui.path_widget import PathWidget
from ui.ui_utils import UiUtils
from ui.ui_components import WbSplitter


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


class ImageFileViewer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image File Viewer")
        self.resize(1024, 800)
        self.folder_path = ""

        layout = QVBoxLayout(self)
        # Show the folder path at the top of the screen
        self.folder_path_select = PathWidget(text="Folder", on_changed=self.on_folder_selected)
        layout.addWidget(self.folder_path_select)

        pane = WbSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(pane, 1)

        left = QWidget()
        ll = QVBoxLayout(left)
        image_extensions = ('.png', '.jpg', '.jpeg', '.gif', '.bmp')
        self.file_listbox = FileFolderListBox(folder_color='gray', extensions=image_extensions, multi_select=False)
        self.file_listbox.itemSelectionChanged.connect(self.show_image_preview)
        self.file_listbox.set_on_folder_changed(self.on_folder_selected)
        ll.addWidget(self.file_listbox, 1)
        for text, q in (("Convert to JPEG (q=20)", 20), ("Convert to JPEG (q=40)", 60), ("Convert to JPEG (q=80)", 80)):
            b = QPushButton(text)
            b.clicked.connect(partial(self.click_convert_to_jpeg, quality=q))
            ll.addWidget(b)
        open_folder_button = QPushButton("Open folder...")
        open_folder_button.clicked.connect(self.open_folder)
        ll.addWidget(open_folder_button)
        pane.add(left, 1)

        right = QWidget()
        rl = QVBoxLayout(right)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        rl.addWidget(self.image_label, 1)
        self.image_size_label = QLabel("Image Size:")
        rl.addWidget(self.image_size_label)
        self.image_dimensions_label = QLabel("Dimensions:")
        rl.addWidget(self.image_dimensions_label)
        pane.add(right, 3)

        self.folder_path = "/"
        self.file_listbox.set_path(self.folder_path)
        self.list_image_files()

    def _selected_path(self):
        selected = self.file_listbox.get_selected()
        if not selected:
            return None
        return os.path.join(self.file_listbox.path, selected[0])

    def click_convert_to_jpeg(self, quality=20):
        """
        Convert the selected PNG image to JPEG with the specified quality. And update the file listbox.
        """
        image_path = self._selected_path()
        if not image_path:
            return

        jpeg_path = convert_png_to_jpeg(image_path, quality=quality)
        self.list_image_files()
        self.file_listbox.select_clear()

        idx = self.file_listbox.index_of_text(os.path.basename(jpeg_path))
        if idx != -1:
            self.file_listbox.select_set(idx)
        self.show_image_preview()

    def open_folder(self):
        folder_path = self.file_listbox.path
        if os.path.isdir(folder_path):
            UiUtils.open_folder(folder_path)

    def on_folder_selected(self, path):
        """
        Callback for when a folder is selected in the file listbox.
        """
        self.folder_path = path
        self.folder_path_select.set_folder(self.folder_path)
        self.file_listbox.set_path(self.folder_path)
        self.list_image_files()

    def list_image_files(self):
        self.file_listbox.refresh_list()

    def show_image_preview(self):
        image_path = self._selected_path()
        if not image_path or os.path.isdir(image_path):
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

        # Does the image have alpha channel? Show it over a checkerboard
        if image.mode == 'RGBA':
            checkered_bg = create_checkerboard_image(image.size)
            image = Image.alpha_composite(checkered_bg, image)

        rgba = image.convert("RGBA")
        qimage = QImage(rgba.tobytes("raw", "RGBA"), rgba.width, rgba.height, QImage.Format.Format_RGBA8888)
        self.image_label.setPixmap(QPixmap.fromImage(qimage))

        image_size_str = file_size_to_string(os.path.getsize(image_path))
        self.image_size_label.setText(f"Image Size: {image_size_str}")
        self.image_dimensions_label.setText(f"Dimensions: {image.width}x{image.height}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    UiUtils(app)
    viewer = ImageFileViewer()
    viewer.show()
    sys.exit(app.exec())
