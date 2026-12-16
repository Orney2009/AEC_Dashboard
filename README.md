# ProControl · AEC Project Dashboard

> **EN** · Project-control dashboard for construction (AEC) projects: cost, schedule and activity tracking, fed live from Google Sheets.
> **FR** · Tableau de bord de pilotage de projets de construction : suivi des coûts, du planning et des activités, alimenté en direct depuis Google Sheets.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![Google Sheets](https://img.shields.io/badge/Google_Sheets_API-34A853?logo=googlesheets&logoColor=white)

## Preview / Aperçu

![Cost control: budget vs actual, CPI and SPI, cost variance by activity](docs/screenshots/cost.jpg)

![Summary: key project indicators](docs/screenshots/summary.jpg)

*Screens shown with demo data. · Captures réalisées avec des données de démonstration.*

## Why this project / Pourquoi ce projet

**EN** · Most construction firms already track their projects in spreadsheets. Instead of asking them to change tools, ProControl reads those sheets as they are and turns them into a live dashboard for site managers and project owners: overall summary, cost control, schedule control and activity details.

**FR** · La plupart des entreprises du BTP suivent déjà leurs chantiers dans des tableurs. Plutôt que de leur imposer un nouvel outil, ProControl lit ces feuilles telles quelles et les transforme en tableau de bord en temps réel pour les conducteurs de travaux et les maîtres d'ouvrage : synthèse globale, maîtrise des coûts, maîtrise des délais, détail des activités.

## Pages

| Page | EN | FR |
| :--- | :--- | :--- |
| Summary | Key project indicators at a glance | Indicateurs clés du projet |
| Cost | Budget vs actual cost control | Suivi budget prévu / réalisé |
| Schedule | Planned vs actual progress | Avancement prévu / réel |
| Activities | Detailed activity table | Tableau détaillé des activités |

---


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

## Author / Auteur

**Orlando DODAHO**, civil engineer and fullstack / AI developer (Cotonou, Bénin).
Ingénieur génie civil et développeur fullstack / IA. [Profil GitHub](https://github.com/Orney2009)
