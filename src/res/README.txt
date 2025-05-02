Resources for Workbench

1. **Icons**:
   - Icons are stored in the `src/res/` directory.
   - Each icon should be a PNG file with a transparent background.
   - Icons are typically from the (Mac) SF Symbols app (Apple addition to XCode [I think]).
   - Export as:
        - 14 point
        - Symbol scale: medium
        - Weight: regular
        - Color: white #FFFFFF (for dark mode), black #000000 (for light mode).
        - Naming:
            - `nameSize` (for the white icon) - the size refers to export point size - it is a convention only. eg. `save14.png`
            - `nameSize_dark` (for the black icon). eg. `save14_dark.png`
            - DO NOT use dots '.' in the name (except for the extension). eg. `save14.png` not `save.14.png` (the light/dark code is a bit simple).
            - If you wish to have a greyed-out (disabled) icon, use the `nameSize_disabled` format. eg. `save14_disabled.png` - for now this is a convention only.
              Use grey RGB #A1A1A1 at 75% opacity.
   - It is recommended to use the TkUtils.image_from_cache method in Workbench to load icons. It has the following benefits:
        - It caches the image, so it is only loaded once.
        - It retains a reference to the image, so it is not garbage collected (this appears to be an issue with tkPhotoImage/tkInter widgets).
        - It is light/dark UI aware. (see naming above).
