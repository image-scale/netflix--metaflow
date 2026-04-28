"""S3 storage module"""


class S3:
    """S3 client wrapper"""
    pass


class S3Storage:
    """S3 storage implementation"""

    datastore_root = None
    s3_client = None

    def save_bytes(self, items, overwrite=False, len_hint=None):
        """Save bytes to S3"""
        raise NotImplementedError
