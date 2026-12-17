import logging
import warnings
from datetime import date

import pytest
from streamlit.testing.v1 import AppTest

from tests.conftest import plain

PROJECT_SHEETS = {
    "Summary": plain(
        ["Activity", "Progress (%)", "Planned Cost", "Actual Cost", "Status"],
        ["Foundation Works", 100, 120000, 125000, "Critical"],
    ),
    # At 11/02/2026: Site Clearing fully planned (30 000), Roofing half of its
    # 20 days (35 000) -> PV 65 000; EV 30 000 + 7 000 = 37 000; AC 111 000.
    "Cost": plain(
        ["Date", "Activity", "Planned Cost", "Actual Cost", "Progress",
         "Planned Start", "Planned Finish",
         "Planned Labor", "Planned Materials", "Planned Equipment",
         "Actual Labor", "Actual Materials", "Actual Equipment"],
        ["15/01/2026", "Site Clearing", 30000, 29000, 1, "05/01/2026", "25/01/2026",
         10500, 15000, 4500, 10150, 14500, 4350],
        ["10/02/2026", "Roofing", 70000, 82000, 0.1, "01/02/2026", "21/02/2026",
         24500, 35000, 10500, 28700, 41000, 12300],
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


def test_sidebar_offers_no_file_import(fake_spreadsheet):
    fake_spreadsheet(PROJECT_SHEETS)

    app, _ = run_app()

    assert not app.get("file_uploader")
    assert not any("DATA IMPORT" in md.value for md in app.sidebar.markdown)


def card(app, title):
    return next(html.value for html in app.get("html") if title in html.value)


def run_app_on(reporting_date):
    app = AppTest.from_file("../main.py", default_timeout=30).run()
    app.sidebar.date_input[0].set_value(reporting_date).run()
    return app


def test_summary_indicators_come_from_the_cost_sheet(fake_spreadsheet):
    fake_spreadsheet(PROJECT_SHEETS)

    app = run_app_on(date(2026, 2, 11))

    assert "XOF 100,000" in card(app, "Total")
    assert "XOF 111,000" in card(app, "Dépenses actuelles")
    assert "111.0% used" in card(app, "Dépenses actuelles")
    assert "XOF 37,000" in card(app, "Valeur Acquise (VA)")
    assert "0.33" in card(app, "CPI (Cost)")
    assert "0.57" in card(app, "SPI (Schedule)")


def test_spi_follows_the_reporting_date(fake_spreadsheet):
    fake_spreadsheet(PROJECT_SHEETS)

    app = run_app_on(date(2026, 3, 1))

    # Everything is planned by then: SPI = 37 000 / 100 000.
    assert "0.37" in card(app, "SPI (Schedule)")


def test_spi_is_shown_as_unavailable_without_planned_dates(fake_spreadsheet):
    header, *rows = PROJECT_SHEETS["Cost"]
    kept = [i for i, cell in enumerate(header) if cell[0] not in ("Planned Start", "Planned Finish")]
    fake_spreadsheet({**PROJECT_SHEETS, "Cost": [[row[i] for i in kept] for row in [header, *rows]]})

    app = run_app_on(date(2026, 2, 11))

    assert "—" in card(app, "SPI (Schedule)")
    assert "0.33" in card(app, "CPI (Cost)")
