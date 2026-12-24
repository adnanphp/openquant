"""Domain error hierarchy."""


class OpenQuantError(Exception):
    """Base error for the platform."""


class ConfigError(OpenQuantError):
    pass


class IngestionError(OpenQuantError):
    pass


class StorageError(OpenQuantError):
    pass


class ModelError(OpenQuantError):
    pass


class NotFoundError(OpenQuantError):
    pass
