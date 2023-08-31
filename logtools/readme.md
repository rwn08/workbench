Sky Logtools
============

Sky Log Tools (Work In Progress)

This is a "first cut" at producing a set of Python classes to parse Sky Q log files and provide functions for common operations on these files.

Functions should be broken down to the level where they perform one operation well, such that:  
* Functions can be readily combined to provide rich functionality.
* It becomes trivially easy to create additional tools.
* Code duplication and maintenance overhead is reduced.


Jan 2020

----

## UPDATE 2023

Introducing Glass Workbench (formerly UI) - a UI front end to drive interactions with Glass/Live.
AS, Device Bridge, Video debug...

Glass Workbench is written in Python/tkInter it has been developed on Mac, minimal testing on Windows *should* work on Unix. Requires the following tools:
* ssh
* adb

### To run
_Command line_  
cd python_logtools/logtools
python3 glass_ui.py

OR  

_Pycharm_  
Launch the glass_ui.py module in Pycharm 

### Coming soon
* Log downloads
* Log parsing
* Image uploads

----

_Richard Wakelin_

Example Functions
-----------------
* Import log (multiple importers included, further importers can be added) to a common underlying model.
* Filter based on any field; PID, module, source file, error.
* Select
* Combine selections


Release Checklist
-----------------

1. Add Bash script header:

    `#!/user/bin/env python3`
2. Added doc comments for all classes/functions.
3. Check if the module itself needs to be run/tested in Python shell and provide convenience class/static method (see NOTES)


## NOTES
* To run a module in DOS:
    python -m module
* Within python shell you CAN run a module, but it's verbose:

    `>>> import runpy`  
    `>>> runpy.run_module("logtools.run_reports")`
    
    Compare with:
    
    `logtools.Reports.run()`
    
    Where:
     
    `class Reports:`  
    `@staticmethod`  
    `def run():`


---
> **MD doc format quick ref:**  
> * _underscore for italics_  
> * **double-star for bold**  
> * `monospace in backticks`  
> * Force line break (rather than paragraph): 2 spaces at end of line.  
> * H1: either double ## prefix OR underline with ==  
> * H2: either single # prefix OR underline with --  
> * Horizontal rule: --- at start of line  
> * >Block quote: > at start of line  
> * Blank line produces paragraph
> * Star for bullets
>  * space space star for next level bullets
>    * etc
> 1. Number dot for list
>   1. space space 
>      1. etc (looks like 5 spaces... hmmm)
>
> _source: http://en.wikipedia.org/wiki/Markdown_
---