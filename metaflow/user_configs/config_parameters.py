"""Config parameters module"""


class ConfigValue(dict):
    """A read-only configuration value wrapper"""

    def __init__(self, value):
        raise NotImplementedError

    def to_dict(self):
        raise NotImplementedError
