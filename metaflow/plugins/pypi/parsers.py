"""Parsers for package specification files"""


class ParserValueError(ValueError):
    """Error raised when parsing fails"""
    pass


def requirements_txt_parser(content):
    """Parse requirements.txt format"""
    raise NotImplementedError


def conda_environment_yml_parser(content):
    """Parse conda environment.yml format"""
    raise NotImplementedError


def pyproject_toml_parser(content):
    """Parse pyproject.toml format"""
    raise NotImplementedError
