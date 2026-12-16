from packagewarden.osv import strip_operator


def test_strip_operator():
    assert strip_operator("==2.31.0") == "2.31.0"
    assert strip_operator(">=1.0") == "1.0"
    assert strip_operator("2.31.0") == "2.31.0"