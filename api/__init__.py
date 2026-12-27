from . import politeFunc, politeIO, politeMath, politeModule, politeTypes


def load_all_apis(api) -> None:
    politeTypes.register(api)
    politeMath.register(api)
    politeIO.register(api)
