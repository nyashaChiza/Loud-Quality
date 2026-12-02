import os

from werkzeug.utils import secure_filename


def File_handler(file, folder, allowed_extensions):
    """Validate an uploaded file.

    Returns [allowed, relative_path, safe_file_name].
    relative_path is the path (relative to the app root) the file should be saved to.
    """
    name = secure_filename(file.filename or "")
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""

    if not name or ext not in allowed_extensions:
        return [False, None, None]

    path = os.path.join(folder, name).replace("\\", "/")
    return [True, path, name]
