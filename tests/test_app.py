import logging
import warnings

import pytest
from streamlit.testing.v1 import AppTest

from tests.conftest import plain

PROJECT_SHEETS = {
    "Summary": plain(
        ["Activity", "Progress (%)", "Planned Cost", "Actual Cost", "Status"],
        ["Foundation Works", 100, 120000, 125000, "Critical"],
    ),
    "Cost": plain(
        ["Date", "Activity", "Planned Cost", "Actual Cost", "Progress",
         "Planned Labor", "Planned Materials", "Planned Equipment",
         "Actual Labor", "Actual Materials", "Actual Equipment"],
        ["15/01/2026", "Site Clearing", 30000, 29000, 1, 10500, 15000, 4500, 10150, 14500, 4350],
        ["10/02/2026", "Roofing", 70000, 82000, 0.1, 24500, 35000, 10500, 28700, 41000, 12300],
    ),
    "Schedule": plain(
        ["Activity", "Delay (days)", "Status"],
        ["Roofing", 21, "Critical"],
    ),
    "Activities": plain(
        ["Activity", "Progress (%)", "Planned Cost", "Actual Cost", "Status"],
        ["Masonry", 20, 60000, 55000, "OK"],
    ),
}


class _Collect(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


@pytest.fixture
def streamlit_deprecations():
    # Streamlit's loggers don't propagate to the root logger, so caplog can't see them.
    logger = logging.getLogger("streamlit.deprecation_util")
    handler = _Collect()
    logger.addHandler(handler)
    yield handler.messages
    logger.removeHandler(handler)


def run_app():
    with warnings.catch_warnings(record=True) as python_warnings:
        warnings.simplefilter("always")
        app = AppTest.from_file("../main.py", default_timeout=30).run()
    return app, [str(w.message) for w in python_warnings if issubclass(w.category, (DeprecationWarning, FutureWarning))]


def test_dashboard_renders_every_tab_from_the_spreadsheet(fake_spreadsheet):
    fake_spreadsheet(PROJECT_SHEETS)

    app, _ = run_app()

    assert not app.exception
    assert not app.warning
    assert [tab.label for tab in app.tabs] == [
        "Sythèse globale", "Contrôle des coûts", "Contrôle du planning", "Détails des activités",
    ]


def test_dashboard_uses_no_deprecated_api(fake_spreadsheet, streamlit_deprecations):
    fake_spreadsheet(PROJECT_SHEETS)

    _, python_deprecations = run_app()

    assert streamlit_deprecations == []
    assert python_deprecations == []
