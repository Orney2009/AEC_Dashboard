import os
from pathlib import Path

import streamlit as st
import pandas as pd
import gspread
from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from gspread.utils import DateTimeOption, ValueRenderOption

cwd = Path(__file__).resolve().parent.parent
load_dotenv(cwd / ".env")

@st.cache_data(ttl=300)
def load_sheet(sheet_name: str | None, worksheet: str):
    scope = [
        "https://www.googleapis.com/auth/spreadsheets.readonly",
        "https://www.googleapis.com/auth/drive.readonly"
    ]

    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if credentials_path:
        credentials_file = Path(credentials_path)
        if not credentials_file.is_absolute():
            credentials_file = cwd / credentials_file
    else:
        credentials_file = cwd / "services/credentials.json"

    creds = Credentials.from_service_account_file(credentials_file, scopes=scope)

    client = gspread.authorize(creds)

    sheet_name = sheet_name or os.getenv("GOOGLE_SHEETS_NAME")
    if not sheet_name:
        raise ValueError("Missing sheet name. Set GOOGLE_SHEETS_NAME or pass sheet_name.")

    sheet = client.open(sheet_name).worksheet(worksheet)
    # Displayed values follow the spreadsheet locale: in fr_FR, "0,75" would be
    # parsed by gspread as 75. Raw values avoid that; dates stay as displayed
    # text because the layouts parse them with dayfirst=True.
    rows = sheet.get_values(
        value_render_option=ValueRenderOption.unformatted,
        date_time_render_option=DateTimeOption.formatted_string,
    )
    if not rows:
        return pd.DataFrame()

    return pd.DataFrame(rows[1:], columns=rows[0])


