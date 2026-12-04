import streamlit as st

def verify_admin(username, password):
    return (
        username == st.secrets["admin"]["username"]
        and password == st.secrets["admin"]["password"]
    )