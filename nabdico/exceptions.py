"""Shared exception types for the nABDICO compiler."""


class NabdicoError(Exception):
    """Base class for user-facing compiler errors."""


class RuleLoadError(NabdicoError):
    """Raised when a YAML rule cannot be loaded into the AST."""


class RuleResolutionError(NabdicoError):
    """Raised when a rule refers to names outside controlled vocabularies."""


class RuleCheckError(NabdicoError):
    """Raised when a rule does not conform to the active profile."""


class VocabularyError(NabdicoError):
    """Raised when a controlled vocabulary is itself malformed."""
