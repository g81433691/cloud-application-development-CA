from difflib import get_close_matches


def find_similar(name: str, popular: list[str]) -> list[str]:
    if name in popular:
        return []
    return get_close_matches(name, popular, n=1, cutoff=0.8)