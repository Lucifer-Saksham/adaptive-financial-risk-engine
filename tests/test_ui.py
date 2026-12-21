from streamlit.testing.v1 import AppTest


def test_ui():
    app = AppTest.from_file("../afrie/app.py", default_timeout=30).run()
    assert not app.exception and len(app.metric) == 4
    if app.toggle:
        app.toggle[0].set_value(False).run()
    app.sidebar.selectbox[0].select("shock").run()
    assert not app.exception and app.sidebar.selectbox[0].value == "shock"
    for index in range(1, 8):
        app.radio[0].set_value(app.radio[0].options[index]).run()
        assert not app.exception
