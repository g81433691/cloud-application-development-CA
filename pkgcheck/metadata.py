def normalise_name(name: str) -> str:
    name = name.lower().replace("_", "-").replace(".", "-")
    while "--" in name:
        name = name.replace("--", "-")
    return name


def parse_requirement(spec: str) -> tuple[str, str | None]:
    for op in ("==", ">=", "<=", "~=", "!=", ">", "<"):
        if op in spec:
            name, version = spec.split(op, 1)
            return normalise_name(name), op + version
    return normalise_name(spec), None