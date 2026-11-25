# Glass Workbench
Glass Workbench is a desktop utility, with functions to support various testing and engineering workflows, including:
- Parse Sky Glass/Live log files and provide functions for common
  operations on these files.
- Provide an interface to drive interactions with Glass/Live; AS,
  Device Bridge, Video debug...
- NEW: Support for automation

## Screenshots:
  https://circulateinteractive.com/glass_workbench/

## Getting Started (Ubuntu)
### Prerequisites
- Install Python v3.11 on your host 
- The UI uses Qt (PySide6), installed via `pip` with the other requirements. On Linux you may need the XCB runtime libraries, e.g. `sudo apt install libxcb-cursor0`
- Install the correct version of `pip`

### Python Virtual Environment
- Create a Python virtual environment
```
$ python -m venv venv
```

### Python Package Dependencies 
```
# Initialise virtual environment
$ . venv/bin/activate

# Install Python package dependencies
$ pip install -r requirements.txt
```

## Getting Started (Windows)
_This process describes a native Windows installation, rather than an installation under WSL._
### Prerequisites
- Launch the **Microsoft Store** app from the Windows search box
- Install python3.11

- Launch Windows **Control Panel** app, and add your the python installation location to the PATH variable. This action needs elevated privileges, so you will need to provide a reason for the IT team to review. I used reason: _Add python to PATH_

- Open a Windows CMD window, and upgrade to the latest version of pip
```
> python -m pip install --upgrade pip
```

- You can now check that your installation is good.
```
> python --version
(Check that you have python 3.11.x)
```

### Python Virtual Environment
- Open a Windows CMD window in the directory where you want to do your work.
```
> cd your-work-directory
> python -m venv venv
```

- Initialise virtual environment
```
> venv\Scripts\activate
```

### Get the workbench source
- Open a web browser on https://git.bskyb.com/RWN08/python_logtools

- Assuming you just want to run the Cherry Workbench, rather than modifying/developing it, you can download the zip file of the Cherry Workbench - this will download a file called `python_logtools-master.zip`

- Use Windows to unzip the python_logtools-master.zip, 
```
(venv) > cd python_logtools-master
```
- Install Python package dependencies
```
(venv) > pip install -r requirements.txt
```

### Run the tool
```
(venv) > cd your-work-directory\src
(venv) > python glass_ui.py
```

## Getting Started (MAC)

### Prerequisites
- clone repo
git clone https://github.com/sky-uk/glass_workbench.git
- Install brew
curl -fsSL https://raw.githubusercontent.com/Homebrew/install/master/install.sh

- Install python
brew install python

### Python Package Dependencies 
pip3 install -r requirements.txt

### Run the tool
```
cd your-work-directory\src
python3 glass_ui.py
```

## Demo mode (no device needed)
Enter the device IP `0.0.0.0` and commands return output previously captured from a real Glass, from the `mocks/`
folder (`<alias>.json` or `<alias>.txt`). Commands with no captured output - reboots, power/state changes,
Cherry/adb, builtins - show `No mock implemented`.

To (re)capture the mocks from a connected device (only read-only commands are ever run):
```
cd src
python3 mock_capture.py --dry-run             # list what would be run / stubbed
python3 mock_capture.py --ip <glass-ip>
```
