# ProControl - AEC Project Dashboard

Streamlit dashboard for AEC project reporting. It renders a sidebar and top navigation, and loads data from Google Sheets for metrics, cost control, schedule control, and activity details.

## Requirements

- Python 3.10+ recommended
- Google service account credentials for Sheets access

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

The app reads Google Sheets using a service account. You can configure it in two ways:

- Set `GOOGLE_APPLICATION_CREDENTIALS` to the path of your JSON key.
- Or place the JSON key at `services/credentials.json` (default fallback).

You also need to set the Sheets name:

```bash
export GOOGLE_SHEETS_NAME="Your Google Sheet Name"
```

## Run

```bash
streamlit run main.py
```

## Project Structure

- `main.py`: Streamlit entry point
- `components/`: UI widgets (navbar, sidebar, cards, tables)
- `layouts/`: Page layouts (summary, cost, schedule, activities)
- `services/`: Data access (Google Sheets)
- `styles/`: Theme settings
