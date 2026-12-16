from dataclasses import dataclass
from datetime import date

import pandas as pd

PLANNED_COST = "Planned Cost"
ACTUAL_COST = "Actual Cost"
PROGRESS = "Progress"
PLANNED_START = "Planned Start"
PLANNED_FINISH = "Planned Finish"


@dataclass(frozen=True)
class EvmIndicators:
    """Earned value indicators at a reporting date, in the sheet's currency.

    pv, sv and spi are None when the sheet has no planned dates; cpi is None
    while nothing has been spent, spi while nothing is planned yet.
    """

    bac: float
    pv: float | None
    ev: float
    ac: float
    cv: float
    sv: float | None
    cpi: float | None
    spi: float | None


def compute_evm(cost_df: pd.DataFrame, reporting_date: date) -> EvmIndicators:
    """Earned value of the activities in the Cost sheet at reporting_date.

    Each row is one activity: Planned Cost is its budget, Progress its physical
    completion (0 to 1), Planned Start / Planned Finish its baseline dates.
    """
    planned = _numbers(cost_df, PLANNED_COST)
    actual = _numbers(cost_df, ACTUAL_COST)
    progress = _numbers(cost_df, PROGRESS)

    bac = planned.sum()
    ev = (planned * progress).sum()
    ac = actual.sum()
    pv = _planned_value(cost_df, planned, reporting_date)

    return EvmIndicators(
        bac=bac,
        pv=pv,
        ev=ev,
        ac=ac,
        cv=ev - ac,
        sv=None if pv is None else ev - pv,
        cpi=ev / ac if ac else None,
        spi=ev / pv if pv else None,
    )


def _numbers(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series(0.0, index=df.index)
    return pd.to_numeric(df[column], errors="coerce").fillna(0.0)


def _planned_value(df: pd.DataFrame, planned: pd.Series, reporting_date: date) -> float | None:
    if PLANNED_START not in df.columns or PLANNED_FINISH not in df.columns:
        return None

    start = _dates(df[PLANNED_START])
    finish = _dates(df[PLANNED_FINISH])
    today = pd.Timestamp(reporting_date)

    # Baseline spread linearly over the planned duration, the usual EVM
    # assumption when no cost-loaded schedule is available.
    duration = (finish - start).dt.days
    elapsed = (today - start).dt.days
    planned_share = (elapsed / duration.where(duration > 0)).clip(0, 1)
    # A zero-length activity is a milestone: all or nothing on its date.
    milestone_reached = (duration == 0) & (today >= finish)
    planned_share = planned_share.fillna(milestone_reached.astype(float))

    return (planned * planned_share).sum()


def _dates(values: pd.Series) -> pd.Series:
    # The sheet is fr_FR (dd/mm/yyyy); ISO is accepted too. dayfirst=True alone
    # would misread ISO dates such as 2026-02-10 as 2 October.
    text = values.astype(str).str.strip()
    french = pd.to_datetime(text, format="%d/%m/%Y", errors="coerce")
    iso = pd.to_datetime(text, format="ISO8601", errors="coerce")
    return french.fillna(iso)
