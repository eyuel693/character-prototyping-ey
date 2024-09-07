from chatbot_ui import ChatbotUI
from dotenv import load_dotenv
import streamlit as st
from firebase_service import get_passcode

load_dotenv()

st.set_page_config(layout="centered")

def check_passcode():
    """Check the passcode entered by the user against the stored passcode."""
    passcode_from_firebase = get_passcode()
    user_passcode = st.session_state.get('passcode_input', '')
    return passcode_from_firebase == user_passcode

# session state for passcode validation
if 'passcode_validated' not in st.session_state:
    st.session_state['passcode_validated'] = False

# If passcode is validated, change page to chatbot UI
if st.session_state['passcode_validated']:
    st.markdown(
        """
        <style>
            .block-container {
                max-width: 100%;
                padding-left: 2rem;
                padding-right: 2rem;
            }
        </style>
        """,
        unsafe_allow_html=True
    )
    app = ChatbotUI()  # Initialize the Chatbot UI
else:
    st.title("Enter Passcode")
    
    st.text_input("Passcode:", type="password", key="passcode_input")

    if st.button("Submit Passcode"):
        if check_passcode():
            st.session_state['passcode_validated'] = True
            st.success("Access granted!")
            # Switch to the chatbot UI
            st.rerun()
        else:
            st.error("Invalid passcode. Please try again.")
