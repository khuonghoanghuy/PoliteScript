from . import politeFunc, politeIO, politeJSON, politeMath, politeModule, politeTypes


def load_all_apis(api) -> None:
    politeTypes.register(api)
    politeMath.register(api)
    politeIO.register(api)
    politeJSON.register(api)
