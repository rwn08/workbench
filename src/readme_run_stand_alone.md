##########################################################
THIS FILE IS *** VERY*** OUT OF DATE
It refers to the use of an earlier version of the code
running on Synamedia infrastructure to process Q logs. 
At that time it was merging Q logs with the (now defunct) 
PA0 logs - containing key-presses which was useful for 
debugging.
##########################################################


# NOTE
The ONLY mode LogTools run in on the "Live log parsing infrastructure"(1) is within Docker. No other modes are supported.

[1] Hereafter "Live".
---

It is possible to run Logtools on a desktop given an appropriate Python (2.7) environment.

Logtools as it's name suggests is a toolkit for writing parsers. When performing a "full" parse 
of LOGlastrun (MW) log, all fields (pid, tif, module etc) are extracted into Logtools data structures.
If you wanted to write a custom parser to extract messages occurring in the same pid in the 5 minutes 
before a "Fatal" event - it should be pretty easy. Custom tools however may not be useful enough to 
include in "Live", so this guide will help you get started on your desktop.

Current version on:
	https://gitlab.hudkins.synamedialabs.com/rwakelin/LogParser

The entry point for the log merge program, is:
	logtools\run_reports.py

Logtools takes input log files:	
	LOGlastrun.log.real
	PA0.LOG

And outputs:
	LOGlastrun_pa0_merged.txt
	
## Environment: Docker
The officially supported environment. See main ./Docker folder for documentation.

## Environment: PyCharm IDE

Add the logtools folder to your project (in this example C:\dev\python\playground).

Edit Run/Debug Configurations
	Script path: C:\dev\python\playground\logtools\run_reports.py
	Python interpreter: Python 2.7
	Working directory: C:\dev\python\playground
	
Where your log files should be in:
	C:\dev\python\playground

Pycharm -> Run

Output:
	LOGlastrun_pa0_merged.txt

## Environment: DOS/powershell

Start python interpreter in your Log folder:

PS C:\dev\python\playground> python
Python 2.7.17 (v2.7.17:c2f86d86e6, Oct 19 2019, 21:01:17) [MSC v.1500 64 bit (AMD64)] on win32
Type "help", "copyright", "credits" or "license" for more information.

>>> import logtools as log
Welcome to Sky log tools

>>> log.Reports.run()
Run Reports...True
Working Dir: C:\dev\python\playground
Output folder: logtools_output exists





