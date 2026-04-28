"""Secrets decorator module"""

from metaflow.exception import MetaflowException


class SecretSpec:
    """Specification for a secret"""

    @classmethod
    def secret_spec_from_str(cls, secret_str, role):
        raise NotImplementedError

    @classmethod
    def secret_spec_from_dict(cls, secret_dict, role):
        raise NotImplementedError

    def to_json(self):
        raise NotImplementedError


def validate_env_vars_across_secrets(all_secrets_env_vars):
    """Validate env vars across multiple secrets"""
    raise NotImplementedError


def validate_env_vars_vs_existing_env(all_secrets_env_vars):
    """Validate env vars against existing environment"""
    raise NotImplementedError


def validate_env_vars(env_vars):
    """Validate env vars format"""
    raise NotImplementedError


def get_secrets_backend_provider(backend_type):
    """Get secrets backend provider by type"""
    raise NotImplementedError
