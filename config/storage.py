from whitenoise.storage import CompressedManifestStaticFilesStorage


class HashedStaticStorage(CompressedManifestStaticFilesStorage):
    """Hashed names in production; tests and local can fall back if the manifest is missing."""

    manifest_strict = False
