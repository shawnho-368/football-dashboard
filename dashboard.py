import streamlit as st
import sqlite3
import pandas as pd
import datetime as dt
from datetime import datetime
import pytz


@st.cache_data
def load_data():
    conn = sqlite3.connect('football_data.db')
    df = pd.read_sql_query('SELECT * FROM matches', conn)
    conn.close()
    return df


def render_matches(df, show_scores=False, show_date=False, timezone='UTC'):
    tz = pytz.timezone(timezone)

    for i, row in df.iterrows():
        utc_time = datetime.strptime(row['date_played'], "%Y-%m-%dT%H:%M:%SZ")
        utc_time = pytz.utc.localize(utc_time)
        local_time = utc_time.astimezone(tz).strftime('%H:%M')
        match_date = utc_time.astimezone(tz).strftime('%B %d, %Y')

        if show_scores:
            home_score = row['full_time_score_home']
            away_score = row['full_time_score_away']
            if home_score is not None and away_score is not None:
                center_content = f"<p style='font-size: 24px'><strong>{int(home_score)} - {int(away_score)}</strong></p>"
            else:
                center_content = "<p><strong>vs.</strong></p>"
        else:
            center_content = f"<p><strong>vs.</strong></p><p>{local_time}</p>"
        
        date_content = f"<p style='font-size: 12px; color: grey'>{match_date}</p>" if show_date else ""

        with st.container():
            home_details, match_details, away_details = st.columns([3, 2, 3])

            with home_details:
                st.markdown(f"""
                    <div style='text-align: center'>
                        <img src='{row['home_team_crest']}' width='80'>
                        <p>{row['home_team']}</p>
                    </div>
                """, unsafe_allow_html=True)

            with match_details:
                st.markdown(f"""
                    <div style='text-align: center; padding-top: 25px'>
                        {center_content}
                        <p style='font-size: 12px; color: grey'>{date_content}</p>
                        <p style='font-size: 12px; color: grey'>{row['competition']}</p>
                        <p style='font-size: 12px; color: grey'>Matchday {row['matchday']}</p>
                    </div>
                """, unsafe_allow_html=True)

            with away_details:
                st.markdown(f"""
                    <div style='text-align: center'>
                        <img src='{row['away_team_crest']}' width='80'>
                        <p>{row['away_team']}</p>
                    </div>
                """, unsafe_allow_html=True)

        st.divider()


# Page config
st.set_page_config(page_title='Football Dashboard', layout='wide')
st.title('Football Dashboard')

# Timezone selector
timezones = ['America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'Europe/London', 'Europe/Paris', 'Europe/Berlin', 'Asia/Tokyo', 'Asia/Dubai', 'Australia/Sydney', 'UTC']
selected_timezone = st.selectbox(label='Timezone', options=timezones, index=timezones.index('UTC'))

df = load_data()

today_tab, recent_tab, scheduled_tab = st.tabs(["Today's Matches", 'Recent Results', 'Scheduled Matches'])

with today_tab:
    today_df = df[df['date_played'].str.contains(str(dt.date.today()))].sort_values(by='date_played')
    st.header(f"Today's Matches - {dt.date.today().strftime('%B %d, %Y')}")
    render_matches(today_df, timezone=selected_timezone)

with recent_tab:
    recent_results_df = df[df['status'] == 'FINISHED'].sort_values(by='date_played', ascending=False)
    st.header('Recent Results')
    render_matches(recent_results_df, show_scores=True, show_date=True, timezone=selected_timezone)

with scheduled_tab:
    scheduled_df = df[df['status'].isin(['TIMED', 'SCHEDULED'])].sort_values(by='date_played')
    st.header('Scheduled Matches')
    render_matches(scheduled_df, show_date=True, timezone=selected_timezone)