import streamlit as st
import pandas as pd
from database import get_available_books, get_all_students, issue_book, get_issued_books, return_book


def issue_book_page():
    st.title("Issue Book")
    st.markdown("Issue available books to enrolled students.")

    available_books = get_available_books()
    students_df = get_all_students()

    student_options = []
    if not students_df.empty:
        student_options = [f"{row['student_id']} - {row['name']}" for _, row in students_df.iterrows()]

    book_options = []
    if not available_books.empty:
        book_options = [f"{row['book_id']} - {row['title']}" for _, row in available_books.iterrows()]

    with st.form(key="issue_form"):
        book_choice = st.selectbox("Choose Book", options=book_options)
        student_choice = st.selectbox("Choose Student", options=student_options)
        issue_date = st.date_input("Issue Date")
        return_date = st.date_input("Return Date")
        submit = st.form_submit_button("Issue Book")

    if submit:
        if not book_choice or not student_choice:
            st.warning("Select both a book and a student.")
        else:
            book_id = book_choice.split(" - ")[0]
            student_id = student_choice.split(" - ")[0]
            message = issue_book(book_id, student_id, issue_date.strftime("%Y-%m-%d"), return_date.strftime("%Y-%m-%d"))
            if "successfully" in message.lower():
                st.success(message)
            else:
                st.error(message)

    st.markdown("---")
    st.subheader("Current Issued Books")
    issued_df = get_issued_books()
    if not issued_df.empty:
        issued_df = issued_df.merge(
            students_df[["student_id", "name"]],
            on="student_id",
            how="left",
        ).rename(columns={"name": "student_name"})
        st.dataframe(issued_df)
    else:
        st.info("No issued books found.")


def return_book_page():
    st.title("Return Book")
    st.markdown("Process book returns and update stock status.")

    issued_df = get_issued_books()
    pending = issued_df[issued_df["status"] == "Issued"]

    if pending.empty:
        st.info("No books currently issued.")
        return

    with st.form(key="return_form"):
        issue_id = st.selectbox("Select issued record", options=pending["id"].tolist())
        submit = st.form_submit_button("Return Book")

    if submit:
        message = return_book(int(issue_id))
        if "successfully" in message.lower() or "returned" in message.lower():
            st.success(message)
        else:
            st.error(message)
