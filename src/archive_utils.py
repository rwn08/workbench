import gzip
import os
import shutil
import tarfile
import zipfile


def default_target_folder(file_path):
    """
    Returns a default target folder for an archive file (i.e. subfolder with same name a archive).
        /abc/def/ghi.zip -> /abc/def/ghi
    :param file_path: The path to the file.
    :return: The default target folder.
    """
    filename_no_ext, ext = os.path.splitext(file_path)
    dir_path = os.path.dirname(file_path)
    return os.path.join(dir_path, filename_no_ext)


def unzip_file(zip_path, extract_to=None):
    """
    Unzips a file to the specified folder.

    :param zip_path: Path to the zip file.
    :param extract_to: Folder where the contents should be extracted.
    """
    if not extract_to:
        extract_to = default_target_folder(zip_path)

    if not os.path.exists(extract_to):
        os.makedirs(extract_to)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"Unzipped {zip_path} to {extract_to}")


def extract_tgz(tgz_path, extract_to):
    """
    Extracts a .tar or .tgz archive to the specified folder.

    :param tgz_path: Path to the .tgz file.
    :param extract_to: Folder where the contents should be extracted.
    """
    if not extract_to:
        extract_to = default_target_folder(tgz_path)

    if not os.path.exists(extract_to):
        os.makedirs(extract_to)

    with tarfile.open(tgz_path, 'r:gz') as tar_ref:
        tar_ref.extractall(extract_to)


def extract_gz(gz_path, extract_to):
    """
    Extracts a .gz archive to the specified folder.

    :param gz_path: Path to the .gz file.
    :param extract_to: Folder where the contents should be extracted.
    """
    if not os.path.exists(extract_to):
        os.makedirs(extract_to)

    file_name = os.path.basename(gz_path).replace('.gz', '')
    output_path = os.path.join(extract_to, file_name)

    with gzip.open(gz_path, 'rb') as f_in:
        with open(output_path, 'wb') as f_out:
            shutil.copyfileobj(f_in, f_out)

    print(f"Extracted {gz_path} to {output_path}")


def decompress_file(file_path, target_folder=None, create_sub_folder=True):
    """
    Decompresses a file to a target folder. Supports .zip, .tgz, .gz and .tar files.
    @param file_path: The path to the file to decompress.
    @param target_folder: The folder to decompress the file to.
    @param create_sub_folder: If you specify the target_folder, should a sub-folder be created?
    """
    filename = os.path.basename(file_path)
    filename_no_ext, ext = os.path.splitext(filename)

    if not target_folder:
        target_folder = default_target_folder(file_path)
    else:
        if create_sub_folder:
            target_folder = os.path.join(target_folder, filename_no_ext)
            os.makedirs(target_folder, exist_ok=True)

    if ext in ['.zip']:
        unzip_file(file_path, target_folder)
    elif ext in ['.tar', '.tgz']:
        extract_tgz(file_path, target_folder)
    elif ext in ['.gz']:
        extract_gz(file_path, target_folder)


def make_tarfile(output_filename, source_dir):
    """
    Make tgz
    https://stackoverflow.com/questions/2032403/how-to-create-full-compressed-tar-file-using-python
    Can throw tarfile.CompressionError, FileNotFoundError
    @param output_filename:
    @param source_dir:
    @return: None
    """
    with tarfile.open(output_filename, "w:gz") as tar:
        tar.add(source_dir, arcname=os.path.basename(source_dir))


def make_tarfile_simple(output_filename, source_dir):
    """
    Make tgz. Consumes exceptions to return a simple string result.
    @param output_filename:
    @param source_dir:
    @return: Text "ok" or error message
    """
    result = 'ok'
    try:
        make_tarfile(output_filename, source_dir)
    except (tarfile.CompressionError, FileNotFoundError) as err:
        result = "Error: " + err.__str__()
    except BaseException as err:
        result = "Error creating archive" + err.__str__()
    return result
