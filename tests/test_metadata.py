from packagewarden.metadata import normalise_name, parse_requirement


def test_normalise_lowercases_and_collapses_separators():
    assert normalise_name("django_rest-framework") == "django-rest-framework"
    assert normalise_name("zope.interface") == "zope-interface"
    assert normalise_name("flask") == "flask"


def test_parse_requirement_splits_name_and_pin():
    name, version = parse_requirement("requests==2.31.0")
    assert name == "requests"
    assert version == "==2.31.0"