"""
File Utils

Functions for dealing with files
"""
import fnmatch
import os

import requests
import shutil

from dict_serialisable import DictSerialisable


class FileSystemObject(DictSerialisable):
    """
    File system object
    """

    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.is_file = os.path.isfile(path)
        self.is_folder = os.path.isdir(path)
        self.size = os.path.getsize(path)
        self.extension = os.path.splitext(path)[1]  # Returns tuple (root, ext) where no ext is '', so no len check.
        self.is_hidden = self.name.startswith(".")

        self.is_present_flag = True  # User flag to temporarily flag if the file is present (used to regenerate the list)

    def __str__(self):
        return self.path

    def __repr__(self):
        return self.path

    def flag_missing(self):
        self.set_present_flag(False)

    def is_missing(self):
        return not self.is_present()

    def set_present_flag(self, present):
        self.is_present_flag = present

    def is_present(self):
        return self.is_present_flag

    @staticmethod
    def serialise_dict():
        result = {"path": None}
        return result


def get_project_root() -> str:
    """
    Project root path
    @return: str full path of project folder
    """
    dir_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return dir_path


def get_user_home() -> str:
    """
    User home path
    @return: str full path of user home folder
    """
    return os.path.expanduser("~")


def get_temp_folder() -> str:
    """
    Get the system temporary folder path
    @return: str full path of the system temporary folder
    """
    return os.path.join(get_user_home(), "tmp", "workbench")


def is_folder_empty(path):
    """
    Check if folder is empty
    This can throw an exception if the path is not a folder.
    """
    return len(os.listdir(path)) == 0


def create_file_path_list(path, pattern="*", exclusion_list=None, include_hidden=False, recursive=True):
    """
    Generate a list of all file paths recursively below the given path (folder)
    """
    matches = []
    if exclusion_list and isinstance(exclusion_list, str):
        exclusion_list = [exclusion_list]

    for root, dir_names, filenames in os.walk(path):
        for filename in fnmatch.filter(filenames, pattern):
            if not exclusion_list or not is_exclude_match(filename, exclusion_list):
                if not include_hidden and filename.startswith("."):
                    continue
                matches.append(os.path.join(root, filename))
        if not recursive:
            break
    return matches


def create_folder_path_list(path, pattern="*", exclusion_list=None, include_hidden=False, recursive=True):
    """
    Generate a list of all file paths recursively below the given path (folder)
    """
    matches = []
    if exclusion_list and isinstance(exclusion_list, str):
        exclusion_list = [exclusion_list]

    for root, dir_names, filenames in os.walk(path):
        for dir_name in fnmatch.filter(dir_names, pattern):
            if not exclusion_list or not is_exclude_match(dir_name, exclusion_list):
                if not include_hidden and dir_name.startswith("."):
                    continue
                matches.append(os.path.join(root, dir_name))
        if not recursive:
            break
    return matches


def is_exclude_match(path, exclusions_list):
    """
    Returns True if any exclusion is found in path
    Exclusions are sub-string matches (NOT regexes or path wildcard matches)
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
    return list(filter(lambda a: is_exclude_match(a, exclusions_list) is False, paths))


def delete_folder_contents(path):
    """
    Remove all folder contents (files and sub-folders)
    https://stackoverflow.com/questions/185936/how-to-delete-the-contents-of-a-folder
    """
    import os
    import shutil

    for root, dirs, files in os.walk(path):
        for f in files:
            os.unlink(os.path.join(root, f))
        for d in dirs:
            shutil.rmtree(os.path.join(root, d))


def download_file(url, folder_path=".", filename=None, timeout=8) -> str:
    """
    Download a file from URL.
    if filename is NOT specified the filename of the source file is used.

    Overwrites if file exists
    throws : requests.exceptions.Timeout, RuntimeError (any non-200 HTTP status), presumably file IO errors
    REVIEW: consider moving to an HTTP utils module
    """
    if not filename:
        filename = url.split('/')[-1]
    file_path = os.path.join(folder_path, filename)
    with requests.get(url, stream=True, timeout=timeout) as r:
        code = r.status_code
        print("File download return code: " + str(code))
        if code == 200:
            # File IO errors may raise exceptions
            with open(file_path, 'wb') as f:
                shutil.copyfileobj(r.raw, f)
        else:
            raise RuntimeError("Request failed, status code: " + str(code) + " url: " + url)

    return file_path


def ensure_folder_exists(folder_path, clean_folder=False):
    """
    Ensure folder exists (by creating it if needed), optionally clean it.
    The built-in os.makedirs() can raise an exception if the folder already exists, which often isn't desired behaviour.
    """
    if os.path.exists(folder_path):
        if clean_folder:
            delete_folder_contents(folder_path)
    else:
        # Create (recursively if needed)
        os.makedirs(folder_path)


def any_non_hidden_files(file_list):
    """
    Checks if any files in the list are not hidden.

    :param file_list: List of file paths.
    :return: True if any file is not hidden, False otherwise.
    """
    for file in file_list:
        if not os.path.basename(file).startswith('.'):
            return True
    return False


def find_first_child_with_files(folder_path, allow_hidden=False):
    """
    Finds the first child folder containing files using depth-first search.

    :param folder_path: Path to the parent folder.
    :return: Path to the first child folder containing files, or None if no such folder is found.
    """
    for root, dirs, files in os.walk(folder_path):
        # print(f"Walk: {root}, {dirs}, {files}")
        if files and (allow_hidden or any_non_hidden_files(files)):
            return root
        for dir in dirs:
            child_path = os.path.join(root, dir)
            result = find_first_child_with_files(child_path, allow_hidden)
            if result:
                return result
    return None


def find_first_child_with_files_matching(folder_path, match, allow_hidden=False, ):
    """
    Finds the first child folder containing files using depth-first search.

    :param folder_path: Path to the parent folder.
    :return: Path to the first child folder containing files, or None if no such folder is found.
    """
    if not match:
        return None

    for root, dirs, files in os.walk(folder_path):
        # print(f"Walk: {root}, {dirs}, {files}")
        if files and (allow_hidden or any_non_hidden_files(files)):
            for file in files:
                if file.find(match) != -1:
                    return root
        for dir in dirs:
            child_path = os.path.join(root, dir)
            result = find_first_child_with_files_matching(child_path, match, allow_hidden)
            if result:
                return result
    return None
