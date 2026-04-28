"""AWS utilities for Metaflow"""


def _try_convert_to_float(value):
    """Try to convert value to float, return None if not possible."""
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def compute_resource_attributes(decos, cur_deco, defaults):
    """Compute resource attributes from decorators and defaults.

    Args:
        decos: List of other decorators (e.g., @resources)
        cur_deco: Current decorator (e.g., @batch or @kubernetes)
        defaults: Dict of default attribute values

    Returns:
        Dict of computed resource attributes
    """
    result = {}

    for attr, default_val in defaults.items():
        # Get value from current decorator
        cur_val = cur_deco.attributes.get(attr)

        # Check if there's a @resources decorator with this attribute
        resources_val = None
        for deco in decos:
            if deco.name == "resources" and attr in deco.attributes:
                resources_val = deco.attributes[attr]

        # Determine the final value
        final_val = None

        # Try to convert to numbers for comparison
        cur_num = _try_convert_to_float(cur_val)
        resources_num = _try_convert_to_float(resources_val)
        default_num = _try_convert_to_float(default_val)

        # If we have numeric values from both cur_deco and resources, take max
        if cur_num is not None and resources_num is not None:
            # When comparing, output as float string
            final_val = str(max(cur_num, resources_num))
        elif cur_num is not None:
            # Only cur_deco has numeric value - keep original string representation
            final_val = str(cur_val)
        elif resources_num is not None:
            # Only resources has numeric value - keep original string representation
            final_val = str(resources_val)
        elif cur_val is not None:
            # cur_deco has a non-None non-numeric value (like string)
            final_val = cur_val
        elif resources_val is not None:
            # resources has a non-None non-numeric value
            final_val = resources_val
        elif default_val is not None:
            # Use default value
            final_val = default_val

        # Only include in result if final value is not None
        if final_val is not None:
            result[attr] = final_val

    return result


def validate_aws_tag(key, value):
    """Validate AWS tag key/value pair.

    Args:
        key: Tag key
        value: Tag value

    Raises:
        ValueError: If validation fails
    """
    # Check key length (max 128)
    if len(key) > 128:
        raise ValueError(f"Tag key exceeds 128 characters: {len(key)}")

    # Check value length (max 256)
    if len(value) > 256:
        raise ValueError(f"Tag value exceeds 256 characters: {len(value)}")

    # Check if key starts with 'aws:' (case insensitive)
    if key.lower().startswith("aws:"):
        raise ValueError(f"Tag key cannot start with 'aws:': {key}")

    # Check if value starts with 'aws:' (case insensitive)
    if value.lower().startswith("aws:"):
        raise ValueError(f"Tag value cannot start with 'aws:': {value}")
