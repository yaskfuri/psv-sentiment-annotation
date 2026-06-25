import uuid
from datetime import datetime
from pathlib import Path
from datetime import datetime, UTC

import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection


COMMENTS_PATH = Path("data/survey_comments_filtered.csv")
QUESTIONS_PER_RESPONDENT = 3
SPREADSHEET_URL = st.secrets["connections"]["gsheets"]["spreadsheet"]

SENTIMENT_OPTIONS = ["Positive", "Neutral", "Negative"]
EMOTION_OPTIONS = [
    "Admiration",
    "Amusement",
    "Approval",
    "Support",
    "Excitement",
    "Gratitude",
    "Optimism",
    "Pride",
    "Relief",
    "Anger",
    "Frustration",
    "Disapproval",
    "Disappointment",
    "Fear",
    "Remorse",
    "Sadness",
    "Confusion",
    "Curiosity",
    "Realization",
    "Surprise",
    "Unclear"
]

COMMUNICATION_STYLES = [
    "Literal",
    "Humour/Meme",
    "Sarcasm/Irony",
    "Banter",
    "Other"
]


st.set_page_config(page_title="Community-based Human Annotation", layout="centered")

# connection with Google Cloud Service
conn = st.connection(
    "gsheets",
    type=GSheetsConnection
)

st.title("Community-based Human Annotation")
st.write(
    "You're participating in the Community-based Human Annotation project for Sentiment Analysis about Dutch Football sentiment in Social Media. " 
    f"You will review {QUESTIONS_PER_RESPONDENT} Dutch football PSV-related comments. " 
    "For each comment, choose the main emotion, the overall sentiment, communication style, and confidence level. "
    "The answers should be based on your thoughts and feelings about each comment."
)


@st.cache_data
def load_comments():
    return pd.read_csv(COMMENTS_PATH)


comments = load_comments()

if "respondent_id" not in st.session_state:
    st.session_state.respondent_id = str(uuid.uuid4())

if "sample" not in st.session_state:
    st.session_state.sample = comments.sample(
        n=min(QUESTIONS_PER_RESPONDENT, len(comments)),
        random_state=None,
    )


with st.form("survey_form"):
    responses = []

    for _, row in st.session_state.sample.iterrows():
        comment_id = row["comment_id"]
        comment_text = row["comment_text"]

        st.markdown("---")
        st.markdown(f"**Comment:** {comment_text}")

        emotion = st.radio(
            "Main emotion",
            EMOTION_OPTIONS,
            key=f"emotion_{comment_id}",
        )

        sentiment = st.radio(
            "Overall sentiment",
            SENTIMENT_OPTIONS,
            key=f"sentiment_{comment_id}",
        )

        communication = st.radio(
            "Communication Style",
            COMMUNICATION_STYLES,
            key=f"communication_{comment_id}",
        )

        confidence = st.slider(
            "How confident are you? 1 being the lowest and 5 the highest confince level you have in your answer.",
            min_value=1,
            max_value=5,
            value=3,
            key=f"confidence_{comment_id}",
        )

        responses.append({
            "timestamp": datetime.now(UTC).isoformat(),
            "respondent_id": st.session_state.respondent_id,
            "comment_id": comment_id,
            "comment_text": comment_text,
            "human_emotion": emotion,
            "human_sentiment": sentiment,
            "communication_style": communication,
            "human_confidence": confidence,
        })

    submitted = st.form_submit_button("Submit answers")

if submitted:
    response_df = pd.DataFrame(responses)
    st.write("Service account:", st.secrets["connections"]["gsheets"]["client_email"])
    st.write("Spreadsheet:", SPREADSHEET_URL)

    try:
        existing_data = conn.read(
            spreadsheet=SPREADSHEET_URL,
            worksheet="responses",
            ttl=0
        )

        updated_data = pd.concat(
            [existing_data, response_df],
            ignore_index=True
        )

        conn.update(
            spreadsheet=SPREADSHEET_URL,
            worksheet="responses",
            data=updated_data
        )

        st.success("Thank you! Your answers were submitted.")

    except Exception as error:
        st.error("Something went wrong while saving your answers.")
        st.write(error)