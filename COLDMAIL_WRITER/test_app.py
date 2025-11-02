import streamlit as st

st.title("Cold Mailer Test")
st.write("This is a test to see if Streamlit is working properly.")

if st.button("Test Button"):
    st.success("Streamlit is working!")