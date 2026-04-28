"""Kubernetes utilities"""

import re

from metaflow.plugins.kubernetes.kubernetes import KubernetesException


def validate_kube_labels(labels):
    """Validate Kubernetes labels.

    Args:
        labels: Dict of label key -> value pairs, or None

    Returns:
        True if labels are valid

    Raises:
        KubernetesException: If any label is invalid
    """
    if labels is None:
        return True

    # Kubernetes label value validation:
    # - Max 63 characters
    # - Must be empty string OR
    # - Must start and end with alphanumeric character
    # - Can contain alphanumeric, -, _, . in the middle
    value_pattern = re.compile(r"^$|^[a-zA-Z0-9]([a-zA-Z0-9._-]*[a-zA-Z0-9])?$")

    for key, value in labels.items():
        if value is None:
            continue

        # Check length (max 63 characters)
        if len(value) > 63:
            raise KubernetesException(
                f"Label value for '{key}' exceeds 63 characters: {len(value)}"
            )

        # Check format
        if not value_pattern.match(value):
            raise KubernetesException(
                f"Invalid label value for '{key}': '{value}'. "
                "Must be empty, or start and end with alphanumeric, "
                "and contain only alphanumeric, -, _, or ."
            )

    return True


def parse_kube_keyvalue_list(items, requires_both):
    """Parse key=value list for Kubernetes.

    Args:
        items: List of strings in "key=value" or "key" format
        requires_both: If True, requires "=" in each item

    Returns:
        Dict of key -> value pairs

    Raises:
        KubernetesException: If requires_both and "=" missing, or duplicate keys
    """
    result = {}

    for item in items:
        if "=" in item:
            key, value = item.split("=", 1)
        else:
            if requires_both:
                raise KubernetesException(
                    f"Item '{item}' must be in 'key=value' format"
                )
            key = item
            value = None

        # Check for duplicate keys
        if key in result:
            raise KubernetesException(
                f"Duplicate key '{key}' in key-value list"
            )

        result[key] = value

    return result
