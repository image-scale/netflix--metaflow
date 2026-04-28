"""Argo Workflows CLI utilities"""

import re


def sanitize_for_argo(name):
    """Sanitize a name for use with Argo Workflows.

    Argo Workflows uses RFC 1123 subdomain naming rules:
    - Only alphanumeric, '-', and '.' allowed
    - Segments (separated by '.') cannot start or end with '-'
    - Multiple dots are collapsed to one

    Args:
        name: The name to sanitize

    Returns:
        Sanitized name suitable for Argo Workflows
    """
    # Step 1: Remove invalid characters (keep alphanumeric, -, .)
    result = re.sub(r"[^a-zA-Z0-9.\-]", "", name)

    # Step 2: Split into segments by '.'
    segments = result.split(".")

    # Step 3: Clean each segment
    cleaned_segments = []
    for i, segment in enumerate(segments):
        # Remove leading dashes
        segment = segment.lstrip("-")

        # For all segments except the last, also remove trailing dashes
        # (last segment keeps trailing dashes as a hash will be appended)
        if i < len(segments) - 1:
            segment = segment.rstrip("-")

        # Only add non-empty segments
        if segment:
            cleaned_segments.append(segment)

    # Step 4: Join with '.'
    return ".".join(cleaned_segments)
