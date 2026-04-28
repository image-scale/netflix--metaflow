"""Conda step decorator"""


class CondaStepDecorator:
    """Step decorator for Conda environments"""

    def __init__(self, attributes=None):
        raise NotImplementedError

    def init(self):
        raise NotImplementedError

    def is_attribute_user_defined(self, attr):
        raise NotImplementedError
