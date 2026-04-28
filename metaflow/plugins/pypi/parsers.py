"""Parsers for package specification files"""

import re


class ParserValueError(ValueError):
    """Error raised when parsing fails"""
    pass


def requirements_txt_parser(content):
    """Parse requirements.txt format.

    Args:
        content: Contents of requirements.txt file

    Returns:
        Dict with 'python' (None) and 'packages' (dict of name -> version)

    Raises:
        ParserValueError: If content contains invalid options like --no-index or -e <package>
    """
    packages = {}
    python = None

    for line in content.splitlines():
        line = line.strip()

        # Skip empty lines and comments
        if not line or line.startswith("#"):
            continue

        # Skip indented lines (like "    # via some-dependency" in Rye lockfiles)
        if line.startswith(" ") or line.startswith("\t"):
            continue

        # Check for invalid pip options (--option)
        if line.startswith("--"):
            raise ParserValueError(f"Invalid requirement line: {line}")

        # Handle editable installs (-e)
        if line.startswith("-e"):
            # Skip local editable installs like "-e file:." or "-e ."
            rest = line[2:].strip()
            if rest.startswith("file:") or rest.startswith("."):
                continue
            # Raise error for remote editable installs like "-e dummypkg==1.1.1"
            raise ParserValueError(f"Invalid requirement line: {line}")

        # Parse package==version format
        match = re.match(r"^([a-zA-Z0-9_-]+)==(.+)$", line)
        if match:
            pkg_name = match.group(1)
            version = match.group(2)
            packages[pkg_name] = version

    return {"python": python, "packages": packages}


def conda_environment_yml_parser(content):
    """Parse conda environment.yml format.

    Args:
        content: Contents of environment.yml file

    Returns:
        Dict with 'python' (version string or None) and 'packages' (dict of name -> version)
    """
    import yaml

    packages = {}
    python = None

    data = yaml.safe_load(content)

    if data and "dependencies" in data:
        for dep in data["dependencies"]:
            if isinstance(dep, str):
                # Handle format: "package = version" or "package=version"
                # Normalize spacing
                dep = dep.replace(" ", "")
                if "=" in dep:
                    parts = dep.split("=")
                    pkg_name = parts[0]
                    version = parts[1] if len(parts) > 1 else None

                    if pkg_name == "python":
                        python = version
                    else:
                        packages[pkg_name] = version

    return {"python": python, "packages": packages}


def pyproject_toml_parser(content):
    """Parse pyproject.toml format.

    Args:
        content: Contents of pyproject.toml file

    Returns:
        Dict with 'python' (version string or None) and 'packages' (dict of name -> version)
    """
    try:
        import tomllib
    except ImportError:
        import tomli as tomllib

    packages = {}
    python = None

    data = tomllib.loads(content)

    # Get requires-python
    if "project" in data:
        python = data["project"].get("requires-python")

        # Get dependencies
        for dep in data["project"].get("dependencies", []):
            # Parse "package==version" format
            match = re.match(r"^([a-zA-Z0-9_-]+)==(.+)$", dep.strip())
            if match:
                pkg_name = match.group(1)
                version = match.group(2)
                packages[pkg_name] = version

    return {"python": python, "packages": packages}
