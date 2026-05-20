import streamlit as st
from database import init_db, authenticate_admin
from modules.login import login_page
from modules.dashboard import dashboard_page
from modules.books import books_page
from modules.students import students_page
from modules.issue_book import issue_book_page, return_book_page
from modules.reports import reports_page

# Initialize database tables on startup
init_db()

# Set page configuration and custom styling
st.set_page_config(page_title="Library Management System", layout="wide", page_icon=":books:")

with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if "username" not in st.session_state:
    st.session_state.username = ""


def main():
    st.sidebar.image("assets/logo.svg", width=120)
    st.sidebar.markdown("# Library Management")
    st.sidebar.markdown("### LibPulse Edition")

    if not st.session_state.authenticated:
        login_page(on_login=handle_login)
        return

    menu = st.sidebar.selectbox(
        "Navigate",
        ["Dashboard", "Books", "Students", "Issue Book", "Return Book", "Reports", "Logout"],
    )

    if menu == "Dashboard":
        dashboard_page()
    elif menu == "Books":
        books_page()
    elif menu == "Students":
        students_page()
    elif menu == "Issue Book":
        issue_book_page()
    elif menu == "Return Book":
        return_book_page()
    elif menu == "Reports":
        reports_page()
    elif menu == "Logout":
        st.session_state.authenticated = False
        st.session_state.username = ""


def handle_login(username: str, password: str):
    if authenticate_admin(username, password):
        st.session_state.authenticated = True
        st.session_state.username = username
        st.success("Welcome back, {}!".format(username.title()))
    else:
        st.error("Invalid username or password.")


if __name__ == "__main__":
    main()
