"""Collection helpers for PoliteScript lists and objects."""


def _list(value):
    if not isinstance(value, list):
        raise TypeError("value must be a list")
    return value


def _object(value):
    if not isinstance(value, dict):
        raise TypeError("value must be an object")
    return value


def _collection(value):
    if not isinstance(value, (list, dict, str)):
        raise TypeError("value must be a list, object, or string")
    return value


def register(api):
    def append(value, item):
        _list(value).append(item)
        return value

    def insert(value, index, item):
        _list(value).insert(index, item)
        return value

    def pop(value, index=-1):
        return _list(value).pop(index)

    def index_of(value, item):
        items = _list(value)
        return items.index(item) if item in items else -1

    register_builtins(api, {
        "PleaseLength": lambda value: len(_collection(value)),
        "PleaseAppend": append,
        "PleaseInsert": insert,
        "PleasePop": pop,
        "PleaseRemoveAt": lambda value, index: _list(value).pop(index),
        "PleaseContains": lambda value, item: item in _collection(value),
        "PleaseIndexOf": index_of,
        "PleaseHas": lambda value, key: key in _object(value),
        "PleaseKeys": lambda value: list(_object(value).keys()),
        "PleaseValues": lambda value: list(_object(value).values()),
        "PleaseEntries": lambda value: [[key, item] for key, item in _object(value).items()],
    }, __name__)


from .registration import register_builtins