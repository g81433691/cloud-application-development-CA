import httpx

OSV_QUERY = "https://api.osv.dev/v1/query"


def strip_operator(spec: str) -> str:
    return spec.lstrip("=<>!~")


def query(name: str, version: str | None = None, timeout: float = 5.0) -> list[str] | None:
    """Return OSV vulnerability IDs for a PyPI package (and version, if given).
    Returns None when OSV could not be reached, so the caller knows the
    package was not actually checked."""
    body = {"package": {"name": name, "ecosystem": "PyPI"}}
    if version:
        body["version"] = strip_operator(version)
    try:
        response = httpx.post(OSV_QUERY, json=body, timeout=timeout)
    except httpx.HTTPError:
        # network error means we have no idea, None says "couldn't check"
        return None
    if response.status_code != 200:
        return None
    # pull out just the ID from each vulnerability in the response
    data = response.json()
    vulns = data.get("vulns", [])
    ids = []
    for vuln in vulns:
        ids.append(vuln["id"])
    return ids
