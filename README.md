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
- Install `python3.11-tk` on your host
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
- Install python3.11. (This will also install python3.11-tkinter)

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
- Run an interactive python session, and check that Tkinter has been installed properly. This should open a small test window. Which you can then close
```
> python
>>> from tkinter import *
>>> Window = Tk()
>>> quit()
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
brew install python-tk@3.11

### Python Package Dependencies 
pip3 install -r requirements.txt

### Run the tool
```
cd your-work-directory\src
python3 glass_ui.py
```
