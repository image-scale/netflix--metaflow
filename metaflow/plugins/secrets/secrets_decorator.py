"""Secrets decorator module"""

import os
import re

from metaflow.exception import MetaflowException
import metaflow.metaflow_config


class SecretSpec:
    """Specification for a secret."""

    def __init__(self, secret_id, secrets_backend_type, role=None, options=None):
        """Initialize secret spec.

        Args:
            secret_id: The identifier for the secret
            secrets_backend_type: The backend type (e.g., 'aws-secrets-manager')
            role: Optional role for accessing the secret
            options: Optional dict of additional options
        """
        self.secret_id = secret_id
        self.secrets_backend_type = secrets_backend_type
        self.role = role
        self.options = options or {}

    @classmethod
    def secret_spec_from_str(cls, secret_str, role):
        """Create SecretSpec from a string.

        Args:
            secret_str: String in format "type.id" or just "id"
            role: Default role if not specified in string

        Returns:
            SecretSpec instance

        Raises:
            MetaflowException: If default backend type is not configured
        """
        # Check if string contains a type prefix (type.id format)
        if "." in secret_str:
            parts = secret_str.split(".", 1)
            secrets_backend_type = parts[0]
            secret_id = parts[1]
        else:
            # Use default backend type
            secrets_backend_type = metaflow.metaflow_config.DEFAULT_SECRETS_BACKEND_TYPE
            if secrets_backend_type is None:
                raise MetaflowException(
                    "DEFAULT_SECRETS_BACKEND_TYPE is not configured. "
                    "Please specify a backend type explicitly (e.g., 'type.secret_id')."
                )
            secret_id = secret_str

        return cls(
            secret_id=secret_id,
            secrets_backend_type=secrets_backend_type,
            role=role,
            options={},
        )

    @classmethod
    def secret_spec_from_dict(cls, secret_dict, role):
        """Create SecretSpec from a dictionary.

        Args:
            secret_dict: Dict with 'id', optional 'type', 'options', 'role'
            role: Default role if not specified in dict

        Returns:
            SecretSpec instance

        Raises:
            MetaflowException: If required fields are invalid
        """
        # Validate 'id' field
        secret_id = secret_dict.get("id")
        if not isinstance(secret_id, str):
            raise MetaflowException(f"Secret 'id' field must be a string, got {type(secret_id)}")

        # Validate 'type' field if present
        secrets_backend_type = secret_dict.get("type")
        if secrets_backend_type is not None:
            if not isinstance(secrets_backend_type, str):
                raise MetaflowException(
                    f"Secret 'type' field must be a string, got {type(secrets_backend_type)}"
                )
        else:
            # Use default backend type
            secrets_backend_type = metaflow.metaflow_config.DEFAULT_SECRETS_BACKEND_TYPE
            if secrets_backend_type is None:
                raise MetaflowException(
                    "DEFAULT_SECRETS_BACKEND_TYPE is not configured. "
                    "Please specify a 'type' field in the secret spec."
                )

        # Validate 'options' field if present
        options = secret_dict.get("options", {})
        if not isinstance(options, dict):
            raise MetaflowException(
                f"Secret 'options' field must be a dict, got {type(options)}"
            )

        # Validate 'role' field if present
        source_role = secret_dict.get("role")
        if source_role is not None:
            if not isinstance(source_role, str):
                raise MetaflowException(
                    f"Secret 'role' field must be a string, got {type(source_role)}"
                )
            # Source-level role wins over decorator-level role
            final_role = source_role
        else:
            final_role = role

        return cls(
            secret_id=secret_id,
            secrets_backend_type=secrets_backend_type,
            role=final_role,
            options=options,
        )

    def to_json(self):
        """Convert to JSON-serializable dict."""
        return {
            "secret_id": self.secret_id,
            "secrets_backend_type": self.secrets_backend_type,
            "role": self.role,
            "options": self.options,
        }


def validate_env_vars_across_secrets(all_secrets_env_vars):
    """Validate that env vars don't overlap across multiple secrets.

    Args:
        all_secrets_env_vars: List of (SecretSpec, env_vars_dict) tuples

    Raises:
        MetaflowException: If same env var key appears in multiple secrets
    """
    seen_keys = {}  # key -> (secret_spec, value)

    for secret_spec, env_vars in all_secrets_env_vars:
        for key, value in env_vars.items():
            if key in seen_keys:
                other_spec, _ = seen_keys[key]
                raise MetaflowException(
                    f"Environment variable '{key}' is defined by multiple secrets: "
                    f"{other_spec.secret_id} and {secret_spec.secret_id}"
                )
            seen_keys[key] = (secret_spec, value)


def validate_env_vars_vs_existing_env(all_secrets_env_vars):
    """Validate that env vars don't conflict with existing environment.

    Args:
        all_secrets_env_vars: List of (SecretSpec, env_vars_dict) tuples

    Raises:
        MetaflowException: If an env var key already exists in os.environ
    """
    for secret_spec, env_vars in all_secrets_env_vars:
        for key in env_vars.keys():
            if key in os.environ:
                raise MetaflowException(
                    f"Environment variable '{key}' from secret '{secret_spec.secret_id}' "
                    f"conflicts with existing environment variable"
                )


def validate_env_vars(env_vars):
    """Validate env vars format.

    Args:
        env_vars: Dict of key -> value

    Raises:
        MetaflowException: If keys or values are invalid
    """
    # Valid env var key pattern: starts with letter or underscore,
    # followed by letters, digits, or underscores
    key_pattern = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

    for key, value in env_vars.items():
        # Check key type
        if not isinstance(key, str):
            raise MetaflowException(
                f"Environment variable key must be a string, got {type(key)}"
            )

        # Check value type
        if not isinstance(value, str):
            raise MetaflowException(
                f"Environment variable value for '{key}' must be a string, got {type(value)}"
            )

        # Validate key format
        if not key_pattern.match(key):
            raise MetaflowException(
                f"Invalid environment variable key '{key}': must start with a letter or "
                "underscore and contain only letters, digits, and underscores"
            )

        # Check for reserved METAFLOW_ prefix
        if key.startswith("METAFLOW_"):
            raise MetaflowException(
                f"Environment variable key '{key}' uses reserved 'METAFLOW_' prefix"
            )


def get_secrets_backend_provider(backend_type):
    """Get secrets backend provider by type.

    Args:
        backend_type: The backend type string

    Returns:
        The provider class/instance

    Raises:
        MetaflowException: If backend type is not found
    """
    # This would normally look up registered providers
    # For now, raise an exception for unknown types
    raise MetaflowException(
        f"Unknown secrets backend type: '{backend_type}'. "
        "No provider registered for this type."
    )
