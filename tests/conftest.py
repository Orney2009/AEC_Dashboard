import pytest
from gspread.exceptions import WorksheetNotFound
from gspread.utils import DateTimeOption, ValueRenderOption
from gspread.worksheet import Worksheet

from services import google_sheets
from services.google_sheets import load_sheet


class FrenchLocaleWorksheet(Worksheet):
    """Stands in for the Google Sheets API on a spreadsheet set to the fr_FR locale.

    Each cell is (stored value, value as displayed in fr_FR). The API returns the
    displayed text unless asked for unformatted values; dates are stored as serial
    numbers and only come back as text with DateTimeOption.formatted_string.
    """

    def __init__(self, cells):
        self._cells = cells

    # Every gspread read method (get_values, get_all_records...) goes through get().
    def get(self, *args, value_render_option=None, date_time_render_option=None, **kwargs):
        unformatted = value_render_option == ValueRenderOption.unformatted
        dates_as_text = date_time_render_option == DateTimeOption.formatted_string
        return [
            [self._render(cell, unformatted, dates_as_text) for cell in row]
            for row in self._cells
        ]

    @staticmethod
    def _render(cell, unformatted, dates_as_text):
        stored, displayed, is_date = (*cell, False)[:3]
        if not unformatted or (is_date and dates_as_text):
            return displayed
        return stored


def date_cell(serial, displayed):
    return (serial, displayed, True)


def plain(*rows):
    """Cells whose displayed text is the same as their stored value."""
    return [[(value, str(value)) for value in row] for row in rows]


@pytest.fixture
def fake_spreadsheet(monkeypatch):
    """Replaces Google Sheets with in-memory worksheets: call it with {title: cells}."""
    load_sheet.clear()
    worksheets = {}

    class FakeClient:
        def open(self, name):
            return self

        def worksheet(self, title):
            if title not in worksheets:
                raise WorksheetNotFound(title)
            return worksheets[title]

    monkeypatch.setattr(google_sheets.Credentials, "from_service_account_file", lambda *a, **k: None)
    monkeypatch.setattr(google_sheets.gspread, "authorize", lambda creds: FakeClient())

    def use(cells_by_title):
        worksheets.update(
            {title: FrenchLocaleWorksheet(cells) for title, cells in cells_by_title.items()}
        )

    yield use
    load_sheet.clear()
