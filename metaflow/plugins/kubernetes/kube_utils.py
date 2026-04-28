"""Kubernetes utilities"""

from metaflow.plugins.kubernetes.kubernetes import KubernetesException


def validate_kube_labels(labels):
    """Validate Kubernetes labels"""
    raise NotImplementedError


def parse_kube_keyvalue_list(items, requires_both):
    """Parse key=value list for Kubernetes"""
    raise NotImplementedError
