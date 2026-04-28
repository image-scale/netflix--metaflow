"""Metaflow code operations"""


class Run:
    """Metaflow Run object"""

    def __init__(self, runspec, _namespace_check=True):
        raise NotImplementedError


def extract_code_package(runspec):
    """Extract code package from a run"""
    raise NotImplementedError


def op_diff(tmpdir):
    """Diff operation"""
    raise NotImplementedError


def op_patch(tmpdir, patch_file):
    """Patch operation"""
    raise NotImplementedError


def op_pull(tmpdir):
    """Pull operation"""
    raise NotImplementedError


def perform_diff(source_dir, target_dir=None, output=False):
    """Perform git diff between directories"""
    raise NotImplementedError


def run_op(runspec, operation):
    """Run an operation on extracted code"""
    raise NotImplementedError
