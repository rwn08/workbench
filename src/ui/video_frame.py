from PySide6.QtWidgets import QGroupBox, QGridLayout, QLabel, QPushButton, QComboBox


class VideoFrame(QGroupBox):
    """
    Video debug options can be obtained from the command line:
    appsservicectl test-preferences
    """

    def pick_video_color(self, color):
        if color == "red":
            self.llama.set_video_bk_red()
        elif color == "magenta":
            self.llama.set_video_bk_magenta()
        else:
            self.llama.set_video_bk()

    def __init__(self, parent, llama):
        super().__init__("Video", parent)
        self.llama = llama

        # TODO: Initialise values from the test-preferences
        grid = QGridLayout(self)
        rows = (("Tiles", llama.set_video_debug_tiles, llama.set_video_debug_tiles_off),
                ("Overlay", llama.set_video_debug_overlay, llama.set_video_debug_overlay_off),
                ("Layers", llama.set_video_debug_layers, llama.set_video_debug_layers_off))
        for row, (label, on, off) in enumerate(rows):
            grid.addWidget(QLabel(label), row, 0)
            bt_on = QPushButton("On")
            bt_on.clicked.connect(lambda _=False, fn=on: fn())
            bt_off = QPushButton("Off")
            bt_off.clicked.connect(lambda _=False, fn=off: fn())
            grid.addWidget(bt_on, row, 1)
            grid.addWidget(bt_off, row, 2)
        grid.setColumnStretch(3, 1)

        grid.addWidget(QLabel("Transparent video"), 0, 4)
        self.combo_video_color = QComboBox()
        self.combo_video_color.addItems(["black", "red", "magenta"])
        self.combo_video_color.setCurrentIndex(-1)
        self.combo_video_color.textActivated.connect(self.pick_video_color)
        grid.addWidget(self.combo_video_color, 0, 5)
