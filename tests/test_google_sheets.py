import pytest

from services.google_sheets import load_sheet
from tests.conftest import date_cell


@pytest.fixture
def sheet(fake_spreadsheet):
    def use(cells):
        fake_spreadsheet({"Cost": cells, "Summary": cells})

    return use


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
