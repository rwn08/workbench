"""
File Utils

Functions for dealing with files
"""
import fnmatch
import os


def create_file_list(path, pattern="*", exclusion_list=None):
    """
    Generate a list of all file paths recursively below the given path (folder)
    """
    matches = []
    for root, dir_names, filenames in os.walk(path):
        for filename in fnmatch.filter(filenames, pattern):
            if not exclusion_list or not exclude_match(filename, exclusion_list):
                matches.append(os.path.join(root, filename))
    return matches


def exclude_match(path, exclusions_list):
    """
    Returns True if any exclusion is found in path
    """
    for ex in exclusions_list:
        if path.find(ex) != -1:
            return True
    return False


def file_list_exclude(paths, exclusions_list):
    """
    Returns a copy of the file list with excluded entries removed.
    Exclusions list is a list of strings for matching (simple find NOT regex)
    """
    return list(filter(lambda a: exclude_match(a, exclusions_list) is False, paths))
