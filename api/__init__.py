"""Register the built-in API modules used by PoliteScript runtimes."""

from . import politeCollections, politeIO, politeJSON, politeMath, politeTypes


def load_all_apis(api) -> None:
    """Register runtime built-ins on an API-compatible context."""
    politeTypes.register(api)
    politeMath.register(api)
    politeIO.register(api)
    politeJSON.register(api)
    politeCollections.register(api)
