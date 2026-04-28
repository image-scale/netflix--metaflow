"""S3 storage module"""


class S3:
    """S3 client wrapper - context manager for S3 operations."""
    pass


class S3PutObject:
    """Object to pass to S3.put_many()."""

    def __init__(self, key, content, encryption=None, metadata=None):
        self.key = key
        self.content = content
        self.encryption = encryption
        self.metadata = metadata


class S3Storage:
    """S3 storage implementation."""

    datastore_root = None
    s3_client = None

    def save_bytes(self, items, overwrite=False, len_hint=None):
        """Save bytes to S3.

        Args:
            items: Iterator of (key, content) or (key, (content, metadata)) tuples
            overwrite: If True, overwrite existing objects
            len_hint: Hint for number of items (affects batching strategy)
        """
        # Threshold for using put_many vs sequential put
        BATCH_THRESHOLD = 2

        # Use put_many if overwriting and we have more items than threshold
        use_batch = overwrite and (len_hint is None or len_hint > BATCH_THRESHOLD)

        # Convert items to list to allow multiple iterations if needed
        items_list = list(items)

        with S3() as s3:
            if use_batch:
                # Use put_many for batch operations
                def make_put_objects():
                    for key, value in items_list:
                        # Check if value is (content, metadata) or just content
                        if isinstance(value, tuple) and len(value) == 2:
                            content, metadata = value
                        else:
                            content = value
                            metadata = None
                        yield S3PutObject(key, content, encryption=None, metadata=metadata)

                s3.put_many(make_put_objects(), overwrite)
            else:
                # Use sequential put for each item
                for key, value in items_list:
                    # Check if value is (content, metadata) or just content
                    if isinstance(value, tuple) and len(value) == 2:
                        content, metadata = value
                    else:
                        content = value
                        metadata = None
                    s3.put(key, content, metadata=metadata)
