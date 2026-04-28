"""Stub generator module"""


class StubGenerator:
    """Generator for type stubs"""

    def __init__(self, output_dir, include_generated_for=True):
        raise NotImplementedError

    def _reset(self):
        raise NotImplementedError

    def _get_element_name_with_module(self, element):
        raise NotImplementedError

    def _exploit_annotation(self, annotation):
        raise NotImplementedError

    def _generate_function_stub(self, name, func):
        raise NotImplementedError

    def _generate_class_stub(self, name, cls):
        raise NotImplementedError

    def _get_module_name_alias(self, module_name):
        raise NotImplementedError
