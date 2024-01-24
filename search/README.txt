## Instructions for the files in this folder

The files in this folder contain regular expressions/patterns that are meant
to be used primarily as input to the `grep` utility when searching logs for
log signatures as follows:
```
grep -f a-regular-expression-file -f another-regular-expression-file ...
```
There are groups of files, each corresponding to a domain area, which are also numbered
in terms of the level of detail they yield when used. The files suffixed with 0
give the lowest possible level of detail and each file with a bigger number
includes an increasing level of detail.

As a result they can be combined in a single search as required depending on
the level of detail required for each domain area.
