"""Conda step decorator"""


class CondaStepDecorator:
    """Step decorator for Conda environments.

    Tracks which attributes were user-defined vs. using defaults.
    Has backward compatibility for 'libraries' attribute (maps to 'packages').
    """

    def __init__(self, attributes=None):
        """Initialize decorator with attributes."""
        self.attributes = attributes or {}
        self._user_defined_attrs = set()

    def init(self):
        """Initialize the decorator, tracking user-defined attributes."""
        # Track which attributes were provided by the user
        self._user_defined_attrs = set(self.attributes.keys())

        # Backward compatibility: if 'libraries' is provided, also mark 'packages' as user-defined
        if "libraries" in self._user_defined_attrs:
            self._user_defined_attrs.add("packages")

    def is_attribute_user_defined(self, attr):
        """Check if an attribute was user-defined.

        Args:
            attr: Attribute name to check

        Returns:
            True if the attribute was provided by the user, False otherwise
        """
        return attr in self._user_defined_attrs
