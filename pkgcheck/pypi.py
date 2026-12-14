import httpx

PYPI_JSON = "https://pypi.org/pypi/{name}/json"


def package_exists(name: str, timeout: float = 5.0) -> bool:
    """True if PyPI knows this project name."""
    try:
        response = httpx.get(PYPI_JSON.format(name=name), timeout=timeout)
    except httpx.HTTPError:
        return False
    return response.status_code == 200