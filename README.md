# Football Dashboard

A Python-based football data dashboard that pulls live match data from the [football-data.org](https://www.football-data.org/) API, stores it in a local SQLite database, and surfaces it through an interactive Streamlit web application.

![Football Dashboard Screenshot](assets/screenshot.png)

---

## Overview

This project was built as a portfolio piece to demonstrate end-to-end data pipeline development — from API integration and automated data fetching through to database storage and interactive visualisation.

The dashboard displays:
- **Today's Matches** — fixtures scheduled for the current day with kickoff times
- **Recent Results** — finished matches from the past 10 days with final scores
- **Scheduled Matches** — upcoming fixtures over the next 10 days

Users can select their local timezone to convert all kickoff times from UTC.

---

## Tech Stack

- **Python** — core language
- **requests** — API calls
- **sqlite3** — local database storage
- **pandas** — data processing and transformation
- **Streamlit** — interactive web dashboard
- **pytz** — timezone conversion
- **python-dotenv** — secure API key management
- **cron** — automated daily data refresh (macOS)

---

## Project Structure

```
football_dashboard/
│
├── fetch.py            # API fetch script and database pipeline
├── dashboard.py        # Streamlit dashboard application
├── football_data.db    # SQLite database (auto-generated, not committed)
├── .env                # API key (not committed)
├── .env.example        # Environment variable template
├── requirements.txt    # Python dependencies
└── README.md
```

---

## How It Works

**Data Pipeline (`fetch.py`)**

The fetch script makes three API calls on each run:
1. Today's matches
2. Finished matches from the past 10 days
3. Scheduled/timed matches for the next 10 days

Results are parsed from JSON, flattened into a list of dictionaries, and inserted into a local SQLite `matches` table using `INSERT OR REPLACE` to handle duplicate records cleanly across runs. The script includes error handling for HTTP errors, connection failures, and database errors.

**Dashboard (`dashboard.py`)**

The Streamlit app reads from the SQLite database using `pd.read_sql_query()` with `@st.cache_data` to avoid redundant database queries on every user interaction. Each tab filters the cached DataFrame by match status and date, then renders each match as a visual row with team crests, names, and either kickoff time or final score depending on the tab.

**Automation**

A cron job runs `fetch.py` daily at 10AM, keeping the database current without any manual intervention.

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/shawnho-368/football-dashboard.git
cd football-dashboard
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Register for a free API key at [football-data.org](https://www.football-data.org/). Then create a `.env` file in the project root:

```
API_KEY=your_api_key_here
```

### 5. Run the fetch script to populate the database

```bash
python fetch.py
```

### 6. Launch the dashboard

```bash
streamlit run dashboard.py
```

---

## Automated Scheduling (macOS)

To run the fetch script daily via cron, open your crontab:

```bash
crontab -e
```

Add the following line, replacing the paths with your own:

```
0 10 * * * /path/to/.venv/bin/python /path/to/fetch.py
```

---

## Key Learnings

- **API integration** — authenticating with a third party REST API, passing query parameters, and handling varied HTTP response codes gracefully
- **Data pipeline design** — separating the data fetching layer from the presentation layer, a core pattern in analytics engineering
- **Database design** — defining a schema, managing primary keys, and using upsert logic to handle incremental data loads without duplicates
- **Automation** — scheduling scripts at the OS level with cron to keep data fresh without manual intervention
- **Environment variable management** — keeping sensitive credentials out of source code using `.env` files and `python-dotenv`
- **Streamlit** — building an interactive data application in pure Python, including caching strategies, multi-tab layout, and timezone-aware datetime handling

---

## Notes

- The free tier of the football-data.org API limits date range queries to 10 days and allows 10 requests per minute
- Match data is stored in UTC and converted to the user's selected timezone at display time
- `football_data.db` is excluded from version control — run `fetch.py` to generate it locally