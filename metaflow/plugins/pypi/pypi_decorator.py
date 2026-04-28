"""PyPI step decorator"""


class PyPIStepDecorator:
    """Step decorator for PyPI packages.

    Tracks which attributes were user-defined vs. using defaults.
    """

    def __init__(self, attributes=None):
        """Initialize decorator with attributes."""
        self.attributes = attributes or {}
        self._user_defined_attrs = set()

    def init(self):
        """Initialize the decorator, tracking user-defined attributes."""
        # Track which attributes were provided by the user
        self._user_defined_attrs = set(self.attributes.keys())

    def is_attribute_user_defined(self, attr):
        """Check if an attribute was user-defined.

        Args:
            attr: Attribute name to check

        Returns:
            True if the attribute was provided by the user, False otherwise
        """
        return attr in self._user_defined_attrs
