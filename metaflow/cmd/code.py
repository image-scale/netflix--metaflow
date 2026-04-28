"""Metaflow code operations"""

import os
import sys
import shutil
import tempfile
from subprocess import run, PIPE


class Run:
    """Metaflow Run object for accessing run data."""

    def __init__(self, runspec, _namespace_check=True):
        """Initialize Run from a runspec like 'FlowName/run_id'."""
        self.runspec = runspec
        self._namespace_check = _namespace_check
        # In real implementation, this would load run data
        # For now, provide a stub code attribute
        self.code = _CodePackage()


class _CodePackage:
    """Stub for code package access."""

    def __init__(self):
        self.tarball = _Tarball()


class _Tarball:
    """Stub for tarball access."""

    def getmembers(self):
        return []

    def extractall(self, path):
        pass


def extract_code_package(runspec):
    """Extract code package from a run.

    Args:
        runspec: Run specification like 'FlowName/run_id'

    Returns:
        tempfile.TemporaryDirectory containing extracted code
    """
    run_obj = Run(runspec, _namespace_check=False)
    tmpdir = tempfile.TemporaryDirectory()

    # Get members and extract
    run_obj.code.tarball.getmembers()
    run_obj.code.tarball.extractall(tmpdir.name)

    return tmpdir


def perform_diff(source_dir, target_dir=None, output=False):
    """Perform git diff between directories.

    Args:
        source_dir: Source directory (extracted code)
        target_dir: Target directory (current working dir if None)
        output: If True, return diff output; if False, pipe to less

    Returns:
        List of diff lines if output=True, None otherwise
    """
    if target_dir is None:
        target_dir = os.getcwd()

    # Check if stdout is a tty for color support
    use_color = sys.stdout.isatty() if not output else False

    # Find files in source dir
    source_files = []
    for root, dirs, files in os.walk(source_dir):
        for f in files:
            full_path = os.path.join(root, f)
            rel_path = os.path.relpath(full_path, source_dir)
            source_files.append((full_path, rel_path))

    all_output = []

    for source_file, rel_path in source_files:
        # Build git diff command
        cmd = [
            "git",
            "diff",
            "--no-index",
            "--exit-code",
            "--color" if use_color else "--no-color",
            "./" + rel_path,
            source_file,
        ]

        result = run(cmd, text=True, stdout=PIPE, cwd=target_dir)

        if result.stdout:
            if output:
                all_output.append(result.stdout)
            else:
                # Pipe to less
                run(["less", "-R"], input=result.stdout, text=True)

    if output:
        return all_output

    return None


def run_op(runspec, operation):
    """Run an operation on extracted code.

    Args:
        runspec: Run specification like 'FlowName/run_id'
        operation: Function to call with tmpdir path
    """
    tmpdir = extract_code_package(runspec)
    try:
        operation(tmpdir.name)
    finally:
        shutil.rmtree(tmpdir.name)


def op_diff(tmpdir):
    """Diff operation - show differences between extracted and current code.

    Args:
        tmpdir: Directory containing extracted code
    """
    perform_diff(tmpdir, output=False)


def op_patch(tmpdir, patch_file):
    """Create a patch file from diff.

    Args:
        tmpdir: Directory containing extracted code
        patch_file: Path to write patch file
    """
    diff_lines = perform_diff(tmpdir, output=True)
    with open(patch_file, "w") as f:
        for line in diff_lines:
            f.write(line)


def op_pull(tmpdir):
    """Pull operation - copy extracted code to current directory.

    Args:
        tmpdir: Directory containing extracted code
    """
    # Copy all files from tmpdir to current directory
    for root, dirs, files in os.walk(tmpdir):
        for f in files:
            src = os.path.join(root, f)
            rel_path = os.path.relpath(src, tmpdir)
            dst = os.path.join(os.getcwd(), rel_path)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
