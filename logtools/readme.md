Sky Logtools
============

Jan 2020

_Richard Wakelin_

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

---