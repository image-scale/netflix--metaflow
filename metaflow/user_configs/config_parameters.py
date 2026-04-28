"""Config parameters module"""


def _wrap_value(value):
    """Wrap a value in ConfigValue if it's a dict, otherwise return as-is (with recursive wrapping for lists/tuples)."""
    if isinstance(value, dict):
        return ConfigValue(value)
    elif isinstance(value, list):
        return [_wrap_value(v) for v in value]
    elif isinstance(value, tuple):
        return tuple(_wrap_value(v) for v in value)
    else:
        return value


def _unwrap_value(value):
    """Convert ConfigValue back to regular dict recursively."""
    if isinstance(value, ConfigValue):
        return {k: _unwrap_value(v) for k, v in dict.items(value)}
    elif isinstance(value, list):
        return [_unwrap_value(v) for v in value]
    elif isinstance(value, tuple):
        return tuple(_unwrap_value(v) for v in value)
    else:
        return value


class ConfigValue(dict):
    """A read-only configuration value wrapper.

    Provides attribute access to dict keys and wraps nested dicts as ConfigValue.
    All modification methods raise TypeError.
    """

    def __init__(self, value):
        """Initialize ConfigValue from a dict."""
        if not isinstance(value, dict):
            raise TypeError("ConfigValue requires a dict")
        # Wrap nested values and initialize the dict
        wrapped = {k: _wrap_value(v) for k, v in value.items()}
        super().__init__(wrapped)

    def __getattr__(self, name):
        """Allow attribute access to dict keys."""
        try:
            return self[name]
        except KeyError:
            raise AttributeError(f"'{type(self).__name__}' object has no attribute '{name}'")

    def to_dict(self):
        """Convert ConfigValue back to a regular dict (recursively unwraps)."""
        return _unwrap_value(self)

    # Make it read-only by raising TypeError on modification attempts
    def __setitem__(self, key, value):
        raise TypeError("ConfigValue is read-only")

    def __delitem__(self, key):
        raise TypeError("ConfigValue is read-only")

    def pop(self, *args):
        raise TypeError("ConfigValue is read-only")

    def popitem(self):
        raise TypeError("ConfigValue is read-only")

    def clear(self):
        raise TypeError("ConfigValue is read-only")

    def update(self, *args, **kwargs):
        raise TypeError("ConfigValue is read-only")

    def setdefault(self, *args):
        raise TypeError("ConfigValue is read-only")
