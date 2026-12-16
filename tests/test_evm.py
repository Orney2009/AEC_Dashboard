from datetime import date

import pandas as pd
import pytest

from analytics.evm import compute_evm

# Reference case worked by hand, reporting date 11/02/2026:
#   A: finished in January             PV 100 000  EV 100 000 x 1    = 100 000
#   B: 01/02 -> 21/02, 10 of 20 days   PV 100 000  EV 200 000 x 0.25 =  50 000
#   C: starts in April                 PV       0  EV                =       0
#   PV 200 000, EV 150 000, AC 160 000, BAC 350 000
#   CPI = 150 000 / 160 000 = 0.9375    SPI = 150 000 / 200 000 = 0.75
REFERENCE = pd.DataFrame({
    "Activity": ["A", "B", "C"],
    "Planned Cost": [100000, 200000, 50000],
    "Actual Cost": [110000, 50000, 0],
    "Progress": [1, 0.25, 0],
    "Planned Start": ["01/01/2026", "01/02/2026", "01/04/2026"],
    "Planned Finish": ["31/01/2026", "21/02/2026", "30/04/2026"],
})
REPORTING_DATE = date(2026, 2, 11)


def test_reference_case():
    evm = compute_evm(REFERENCE, REPORTING_DATE)

    assert evm.bac == 350000
    assert evm.pv == pytest.approx(200000)
    assert evm.ev == pytest.approx(150000)
    assert evm.ac == 160000
    assert evm.cv == pytest.approx(-10000)
    assert evm.sv == pytest.approx(-50000)
    assert evm.cpi == pytest.approx(0.9375)
    assert evm.spi == pytest.approx(0.75)


def test_planned_value_is_spread_linearly_between_start_and_finish():
    evm = compute_evm(REFERENCE.iloc[[1]], date(2026, 2, 6))

    assert evm.pv == pytest.approx(200000 * 5 / 20)


def test_no_planned_value_before_any_activity_starts():
    evm = compute_evm(REFERENCE, date(2025, 12, 1))

    assert evm.pv == 0
    assert evm.spi is None


def test_whole_budget_is_planned_once_every_activity_should_be_finished():
    evm = compute_evm(REFERENCE, date(2026, 12, 16))

    assert evm.pv == pytest.approx(350000)
    assert evm.spi == pytest.approx(150000 / 350000)


def test_milestone_with_same_start_and_finish_is_planned_from_that_day():
    milestone = REFERENCE.iloc[[0]].assign(**{"Planned Start": "15/01/2026", "Planned Finish": "15/01/2026"})

    assert compute_evm(milestone, date(2026, 1, 14)).pv == 0
    assert compute_evm(milestone, date(2026, 1, 15)).pv == pytest.approx(100000)


def test_cpi_is_undefined_before_any_cost_is_incurred():
    evm = compute_evm(REFERENCE.assign(**{"Actual Cost": 0}), REPORTING_DATE)

    assert evm.ac == 0
    assert evm.cpi is None


def test_spi_is_undefined_without_planned_dates():
    evm = compute_evm(REFERENCE.drop(columns=["Planned Start", "Planned Finish"]), REPORTING_DATE)

    assert evm.pv is None
    assert evm.sv is None
    assert evm.spi is None
    assert evm.cpi == pytest.approx(0.9375)


def test_values_read_as_text_and_iso_dates_are_accepted():
    as_text = REFERENCE.astype(str).assign(**{
        "Planned Start": ["2026-01-01", "2026-02-01", "2026-04-01"],
        "Planned Finish": ["2026-01-31", "2026-02-21", "2026-04-30"],
    })

    evm = compute_evm(as_text, REPORTING_DATE)

    assert evm.cpi == pytest.approx(0.9375)
    assert evm.spi == pytest.approx(0.75)


def test_empty_sheet_gives_no_indicators():
    evm = compute_evm(pd.DataFrame(), REPORTING_DATE)

    assert (evm.bac, evm.ev, evm.ac) == (0, 0, 0)
    assert evm.cpi is None
    assert evm.spi is None
