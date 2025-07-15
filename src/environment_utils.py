"""
# Example usage
print(is_package_installed("numpy"))  # True if numpy is installed
print(is_package_installed("nonexistent_package"))  # False
"""

import importlib.util


def is_package_installed(package_name):
    """
    Check if a package is installed in the current Python environment.
    :param package_name:
    :return: bool
    """
    return importlib.util.find_spec(package_name) is not None
