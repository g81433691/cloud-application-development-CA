from packagewarden.typosquat import find_similar

# first ones that come to mind

POPULAR = ["requests", "urllib3", "numpy", "django", "flask", "pydantic", "sqlalchemy"]


# a trnsposed name should get flagged as similar the real package
def test_find_similar_flags_transposition():
    assert find_similar("reqeusts", POPULAR) == ["requests"]


# an exact match is not a typosquat in and of itself
def test_find_similar_ignores_exact_match():
    assert find_similar("requests", POPULAR) == []


# a completely different name should not match 
def test_find_similar_unrelated_name():
    assert find_similar("totallydifferent", POPULAR) == []