"""Metaflow - Human-centric ML framework"""

from metaflow.version import version as __version__


class Runner:
    """Metaflow Runner for executing flows"""

    def __init__(self, flow_path, cwd=None, environment=None, config_value=None, **kwargs):
        raise NotImplementedError

    def run(self, **kwargs):
        raise NotImplementedError

    def spin(self, pathspec, persist=True, artifacts_module=None, skip_decorators=False, **kwargs):
        raise NotImplementedError


class Flow:
    """Metaflow Flow object"""

    def __init__(self, name, _namespace_check=True):
        raise NotImplementedError

    @property
    def latest_run(self):
        raise NotImplementedError


class Task:
    """Metaflow Task object"""

    def __init__(self, pathspec, _namespace_check=True):
        raise NotImplementedError


def inspect_spin(flows_dir):
    """Setup metadata provider for spin inspection"""
    raise NotImplementedError
