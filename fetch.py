import requests
import os
from dotenv import load_dotenv
import sqlite3
import datetime as dt
from pathlib import Path


# Read information (key-value pairs) from the .env file and stores it as environment variables 
load_dotenv(dotenv_path=Path(__file__).parent / '.env')
secret = os.environ.get("API_KEY")


# Function to call API and insert responses into database table
def fetch_and_store_matches(params, conn, cur):
        
    # API URL, headres, and response
    uri = 'https://api.football-data.org/v4/matches'
    headers = {'X-Auth-Token': secret }
    response = requests.get(uri, headers=headers, params=params)
    response.raise_for_status()

    # List to hold all match records that are iterated through below
    match_records = list() 

    # Iterate through each match in the API response. Add record to match_records list
    for match in response.json()['matches']:
        record = {}
        record['id'] = match['id']
        record['area_name'] = match['area']['name']
        record['area_flag'] = match['area']['flag']
        record['competition'] = match['competition']['name']
        record['competition_type'] = match['competition']['type']
        record['competition_emblem'] = match['competition']['emblem']
        record['season_start'] = match['season']['startDate']
        record['season_end'] = match['season']['endDate']
        record['matchday'] = match['matchday']
        record['stage'] = match['stage']
        record['match_group'] = match['group']
        record['date_played'] = match['utcDate']
        record['status'] = match['status']
        record['home_team'] = match['homeTeam']['name']
        record['home_team_crest'] = match['homeTeam']['crest']
        record['away_team'] = match['awayTeam']['name']
        record['away_team_crest'] = match['awayTeam']['crest']
        record['winner'] = match['score']['winner']
        record['duration'] = match['score']['duration']
        record['full_time_score_home'] = match['score']['fullTime']['home']
        record['full_time_score_away'] = match['score']['fullTime']['away']
        record['half_time_score_home'] = match['score']['halfTime']['home']
        record['half_time_score_away'] = match['score']['halfTime']['away']
        match_records.append(record)

    # Converting values in match_records from dictionary to tuples to work with executemany
    converted_match_records = list()
    for record in match_records:
        converted_match_records.append(tuple(record.values()))

    # Inserting or updating rows from converted_match_records
    cur.executemany('''INSERT OR REPLACE INTO matches (id, area_name, area_flag, competition, competition_type, 
                    competition_emblem, season_start, season_end, matchday, stage, match_group, 
                    date_played, status, home_team, home_team_crest, away_team, 
                    away_team_crest, winner, duration, full_time_score_home, 
                    full_time_score_away, half_time_score_home, half_time_score_away)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        converted_match_records)

def run_fetch():
    # Initializing db connection variable to None
    conn = None

    # Date variables
    today = (dt.date.today()).strftime('%Y-%m-%d')
    dateFrom = (dt.date.today() - dt.timedelta(days=10)).strftime('%Y-%m-%d')
    dateTo = (dt.date.today() + dt.timedelta(days=10)).strftime('%Y-%m-%d')

    try:
        # Creating database connection and cursor
        conn = sqlite3.connect('football_data.db')
        cur = conn.cursor()

        cur.execute('''CREATE TABLE IF NOT EXISTS matches (
        id INT PRIMARY KEY,
        area_name TEXT,
        area_flag TEXT,
        competition TEXT,
        competition_type TEXT,
        competition_emblem TEXT,
        season_start TEXT,
        season_end TEXT,
        matchday INTEGER,
        stage TEXT,
        match_group TEXT,
        date_played TEXT,
        status TEXT,
        home_team TEXT,
        home_team_crest TEXT,
        away_team TEXT,
        away_team_crest TEXT,
        winner TEXT,
        duration TEXT,
        full_time_score_home INTEGER,
        full_time_score_away INTEGER,
        half_time_score_home INTEGER,
        half_time_score_away INTEGER)''')

        # Getting today's match data
        fetch_and_store_matches({}, conn, cur)

        # Getting completed matches' data from 10 days to date
        fetch_and_store_matches({'dateFrom': dateFrom, 'dateTo': today, 'status': 'FINISHED'}, conn, cur)

        # Getting scheduled matches' data from today to 10 days later
        fetch_and_store_matches({'dateFrom': today, 'dateTo': dateTo, 'status': 'TIMED,SCHEDULED'}, conn, cur)

        # Commit changes
        conn.commit()

    except requests.exceptions.HTTPError as e:
        print(f'The API call returned with a {e.response.status_code} error. Please try again later')

    except requests.exceptions.ConnectionError:
        print(f'The API connection was unable to be established. Please try again later')

    except requests.exceptions.Timeout:
        print(f'The API connection timed out. Please try again later')

    except sqlite3.Error:
        print(f'There was an error during a database operation. Please try again later')

    finally:
        # Closing connection
        conn.close() if conn else print('There is no available connection to close')


