import pytest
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


@pytest.fixture
def sheet(monkeypatch):
    load_sheet.clear()
    holder = {}

    class FakeClient:
        def open(self, name):
            return self

        def worksheet(self, title):
            return holder["worksheet"]

    monkeypatch.setattr(google_sheets.Credentials, "from_service_account_file", lambda *a, **k: None)
    monkeypatch.setattr(google_sheets.gspread, "authorize", lambda creds: FakeClient())

    def use(cells):
        holder["worksheet"] = FrenchLocaleWorksheet(cells)

    yield use
    load_sheet.clear()


def test_decimals_typed_in_a_french_sheet_keep_their_value(sheet):
    sheet([
        [("Activity", "Activity"), ("Progress", "Progress")],
        [("Slab Casting", "Slab Casting"), (0.75, "0,75")],
        [("Masonry", "Masonry"), (0.4, "0,4")],
    ])

    df = load_sheet("aec-dashboard", "Cost")

    assert df["Progress"].tolist() == [0.75, 0.4]


def test_thousands_separators_do_not_alter_amounts(sheet):
    sheet([
        [("Planned Cost", "Planned Cost")],
        [(120000, "120 000")],
        [(1234.5, "1 234,5")],
    ])

    df = load_sheet("aec-dashboard", "Cost")

    assert df["Planned Cost"].tolist() == [120000, 1234.5]


def test_dates_come_back_as_displayed_text(sheet):
    sheet([
        [("Date", "Date")],
        [date_cell(46037, "15/01/2026")],
    ])

    df = load_sheet("aec-dashboard", "Cost")

    assert df["Date"].tolist() == ["15/01/2026"]


def test_columns_follow_the_header_row(sheet):
    sheet([
        [("", ""), ("Activity", "Activity"), ("Status", "Status")],
        [("", ""), ("Roofing", "Roofing"), ("Critical", "Critical")],
    ])

    df = load_sheet("aec-dashboard", "Summary")

    assert list(df.columns) == ["", "Activity", "Status"]
    assert df.to_dict("records") == [{"": "", "Activity": "Roofing", "Status": "Critical"}]
