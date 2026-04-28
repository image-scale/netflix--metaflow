"""Stub generator module"""

import inspect
import typing
from typing import ForwardRef, TypeVar, get_origin, get_args


class StubGenerator:
    """Generator for type stubs.

    Generates .pyi stub files for Python modules with proper type annotations.
    """

    def __init__(self, output_dir, include_generated_for=True):
        """Initialize stub generator.

        Args:
            output_dir: Directory to write stub files
            include_generated_for: Whether to include generator comment
        """
        self.output_dir = output_dir
        self.include_generated_for = include_generated_for
        self._typing_imports = set()
        self._typevars = set()
        self._imports = set()
        self._current_module_name = None
        self._current_name = None

    def _reset(self):
        """Reset internal state for generating a new module."""
        self._typing_imports = set()
        self._typevars = set()
        self._imports = set()

    def _get_module_name_alias(self, module_name):
        """Convert module name to safe alias.

        Args:
            module_name: Original module name

        Returns:
            Aliased module name (metaflow_extensions -> metaflow.mf_extensions)
        """
        if module_name.startswith("metaflow_extensions"):
            return module_name.replace("metaflow_extensions", "metaflow.mf_extensions", 1)
        return module_name

    def _get_element_name_with_module(self, element):
        """Convert a type/class to its string representation.

        Args:
            element: A type, class, TypeVar, ForwardRef, or string annotation

        Returns:
            String representation suitable for stub file
        """
        # Handle None
        if element is None:
            return ""

        # Handle NoneType
        if element is type(None):
            return "None"

        # Handle string annotations (forward references as strings)
        if isinstance(element, str):
            return f'"{element}"'

        # Handle ForwardRef
        if isinstance(element, ForwardRef):
            return f'"{element.__forward_arg__}"'

        # Handle TypeVar
        if isinstance(element, TypeVar):
            self._typevars.add(element.__name__)
            return element.__name__

        # Handle NewType (has __supertype__ attribute)
        if hasattr(element, "__supertype__") and hasattr(element, "__name__"):
            self._typevars.add(element.__name__)
            return element.__name__

        # Handle builtin types
        if element in (int, str, float, bool, bytes, list, dict, set, tuple, object):
            return element.__name__

        # Handle ellipsis
        if element is ...:
            return "..."

        # Handle generic types (typing.List, typing.Dict, etc.)
        origin = get_origin(element)
        if origin is not None:
            # Get the type name
            type_name = self._get_generic_type_name(element, origin)

            # Get arguments
            args = get_args(element)
            if args:
                arg_strs = []
                for arg in args:
                    # Handle list of types (Callable's first arg is a list of param types)
                    if isinstance(arg, list):
                        inner_args = [self._get_element_name_with_module(a) for a in arg]
                        arg_strs.append("[" + ", ".join(inner_args) + "]")
                    else:
                        arg_str = self._get_element_name_with_module(arg)
                        arg_strs.append(arg_str)

                return f"{type_name}[{', '.join(arg_strs)}]"
            return type_name

        # Handle class objects
        if isinstance(element, type):
            module = inspect.getmodule(element)
            if module is not None:
                module_name = self._get_module_name_alias(module.__name__)
                self._typing_imports.add(module_name)
                return f"{module_name}.{element.__name__}"
            else:
                # Fallback to just class name
                return element.__name__

        # Handle other typing constructs
        if hasattr(element, "__module__") and element.__module__ == "typing":
            return f"typing.{element.__name__}"

        # Fallback
        return str(element)

    def _get_generic_type_name(self, element, origin):
        """Get the name of a generic type.

        Args:
            element: The generic type alias
            origin: The origin type

        Returns:
            String name like 'typing.List'
        """
        # Handle user-defined generic classes (their origin is the class itself)
        # But not builtins or collections.abc types
        if isinstance(origin, type) and origin.__module__ not in ("typing", "builtins", "collections.abc"):
            # This is a user-defined generic class
            module = inspect.getmodule(origin)
            if module is not None:
                module_name = self._get_module_name_alias(module.__name__)
                self._typing_imports.add(module_name)
                return f"{module_name}.{origin.__name__}"
            return origin.__name__

        # Get the _name attribute if available (e.g., 'List', 'Dict')
        if hasattr(element, "__name__"):
            return f"typing.{element.__name__}"
        elif hasattr(element, "_name") and element._name:
            return f"typing.{element._name}"
        else:
            # Try to get from origin
            origin_name = getattr(origin, "__name__", str(origin))
            # Handle union types
            if origin is typing.Union:
                return "typing.Union"
            return f"typing.{origin_name}"

    def _exploit_annotation(self, annotation):
        """Format an annotation for stub file.

        Args:
            annotation: Type annotation

        Returns:
            String like ': type_name' or empty string if no annotation
        """
        if annotation is None:
            return ""
        if annotation is inspect.Parameter.empty:
            return ""

        type_str = self._get_element_name_with_module(annotation)
        return f": {type_str}"

    def _generate_function_stub(self, name, func):
        """Generate a function stub.

        Args:
            name: Function name
            func: Function object

        Returns:
            Stub string for the function
        """
        try:
            sig = inspect.signature(func)
        except (ValueError, TypeError):
            return f"def {name}(*args, **kwargs): ..."

        # Build parameters
        params = []
        for param_name, param in sig.parameters.items():
            param_str = param_name

            # Add annotation
            if param.annotation is not inspect.Parameter.empty:
                type_str = self._get_element_name_with_module(param.annotation)
                param_str += f": {type_str}"

            # Add default
            if param.default is not inspect.Parameter.empty:
                if param.annotation is not inspect.Parameter.empty:
                    param_str += " = ..."
                else:
                    param_str += "=..."

            # Handle *args and **kwargs
            if param.kind == inspect.Parameter.VAR_POSITIONAL:
                param_str = "*" + param_str
            elif param.kind == inspect.Parameter.VAR_KEYWORD:
                param_str = "**" + param_str

            params.append(param_str)

        # Build return type
        return_str = ""
        if sig.return_annotation is not inspect.Signature.empty:
            return_type = self._get_element_name_with_module(sig.return_annotation)
            return_str = f" -> {return_type}"

        return f"def {name}({', '.join(params)}){return_str}: ..."

    def _generate_class_stub(self, name, cls):
        """Generate a class stub.

        Args:
            name: Class name
            cls: Class object

        Returns:
            Stub string for the class
        """
        lines = [f"class {name}:"]

        # Get methods
        has_content = False
        for method_name in dir(cls):
            if method_name.startswith("_") and method_name not in ("__init__", "__call__"):
                continue

            try:
                method = getattr(cls, method_name)
                if callable(method) and not isinstance(method, type):
                    method_stub = self._generate_function_stub(method_name, method)
                    lines.append(f"    {method_stub}")
                    has_content = True
            except (AttributeError, TypeError):
                pass

        if not has_content:
            lines.append("    ...")

        return "\n".join(lines)
