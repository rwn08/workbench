from tkinter import *

if __name__ == '__main__':
    root = Tk()
    root.title("Font test")
    root.geometry("250x600")

    """
TkDefaultFont
TkTextFont
TkFixedFont
TkMenuFont
TkHeadingFont
TkCaptionFont
TkSmallCaptionFont
TkIconFont
TkTooltipFont    
    """

    fonts = ["TkDefaultFont",
             "TkTextFont",
             "TkFixedFont",
             "TkMenuFont",
             "TkHeadingFont",
             "TkCaptionFont",
             "TkSmallCaptionFont",
             "TkIconFont",
             "TkTooltipFont"]

    for f in fonts:
        l = Label(root, text="Hello: " + f + " " + chr(0x25BE) + " " + chr(0x25BC), font=f)
        l.pack()

    root.mainloop()
