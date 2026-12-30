"""Reference addon demonstrating the PoliteScript addon contract."""
from api.registration import register_builtins


ADDON_NAME = "HelloAddon"
ADDON_VERSION = "0.1.0"
POLITESCRIPT_ADDON_API_VERSION = 1


def addon_greet(name="World"):
    return f"Hello, {name}! This greeting came from an addon."


def register(api):
    register_builtins(
        api,
        {
            "AddonGreet": addon_greet,
        },
        __name__,
    )
