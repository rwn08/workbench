Sky Logtools
============

Sky Log Tools (Work In Progress)

This is a "first cut" at producing a set of Python classes to parse Sky Q log files and provide functions for common operations on these files.

Functions should be broken down to the level where they perform one operation well, such that:  
* Functions can be readily combined to provide rich functionality.
* It becomes trivially easy to create additional tools.
* Code duplication and maintenance overhead is reduced.


Jan 2020
_Richard Wakelin_

----

## UPDATE 2023

Introducing Glass Workbench (formerly UI) - a UI front end to drive interactions with Glass/Live.
AS, Device Bridge, Video debug...

Glass Workbench is written in Python/tkInter it has been developed on Mac, minimal testing on Windows *should* work on Unix. Requires the following tools:
* ssh
* adb

### Repo host (official home)
https://git.bskyb.com/RWN08/python_logtools

### To run
_Command line_  
`cd python_logtools/logtools`
`python3 glass_ui.py`

OR  

_Pycharm_  
Launch the glass_ui.py module in Pycharm 


## Conventions
As Hackweek 2023 is about to kick off and LogTools will progress beyond a solo project, we need to agree on a few things:

### Agile/Git
* This has been a very agile project to date, in the short term (Hackweek) it will stay that way:
  * Pick a feature, create a rough implementation, push it to a *branch*. Review the feature.
  * Regularly review code for structure, tech debt:
    * Call it what it IS (see comments below).
    * Small reusable modules are good.
    * Decoupling models and functionality from UI is important. Understand SOLID; callbacks and delegates are your friends.
    * Refactor before we're swamped with TODOs.
    * Don't neglect comments, esp class/method docstrings - they set expectations, think about corner cases - is the empty return case: [] or None?
  * No pointing, no code reviews, no CI/CD pipeline.
  * Unit tests are good for confidence in reusable components, but take a toll on agility - call it the way you see it.
  * Master branch IS the product. 
    * Don't break it (esp. by adding build/environment dependencies).
    * It doesn't have to be fully working, just the best we have.

### Code annotations
We use the following comment prefixes - these play well with Pycharm's 'TODO' annotation system (text CASE isn't mandated, but CAPS is often used):  
FEATURE: Something that is user facing that adds value that we intend to deliver.  
FUTURE: Capture an idea that could turn into a feature.  
FIXME: A bug or important code-revision needing priority.  
HACK: A fudge, may be covering a bug, or preventing full functionality or temp test code.  
TODO: Minor feature or tech debt.  

### Coming soon
* Log downloads
* Log parsing
* Image uploads

----

# Original Logtools Documentation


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