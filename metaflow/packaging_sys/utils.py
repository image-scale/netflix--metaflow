"""Packaging system utilities"""

import os


def walk(root, exclude_hidden=True):
    """Walk directory tree, yielding (full_path, relative_path).

    Args:
        root: The root directory to walk
        exclude_hidden: If True, exclude hidden directories and files UNDER root
                        (but not hidden ancestors of root itself)

    Yields:
        (full_path, relative_path) tuples for all files in the tree
    """
    root = os.path.abspath(root)

    for dirpath, dirnames, filenames in os.walk(root):
        # If excluding hidden, filter out hidden directories from further traversal
        # This only affects dirs under root, not ancestors of root
        if exclude_hidden:
            # Get relative path from root to current dir
            rel_dir = os.path.relpath(dirpath, root)

            # Check if any part of the relative path is hidden (starts with .)
            # Skip if this directory is under a hidden directory
            if rel_dir != ".":
                path_parts = rel_dir.split(os.sep)
                if any(part.startswith(".") for part in path_parts):
                    # Don't traverse into this directory
                    dirnames[:] = []
                    continue

            # Filter out hidden directories from further traversal
            dirnames[:] = [d for d in dirnames if not d.startswith(".")]

        # Yield all files in this directory
        for filename in filenames:
            if exclude_hidden and filename.startswith("."):
                continue

            full_path = os.path.join(dirpath, filename)
            rel_path = os.path.relpath(full_path, root)
            yield (full_path, rel_path)
