import streamlit as st
from database import add_book, get_all_books, search_books, update_book, delete_book


def books_page():
    st.title("Book Management")
    st.write("Add, edit, delete, or search library books from this page.")

    with st.expander("Add New Book"):
        with st.form(key="add_book_form"):
            book_id = st.text_input("Book ID")
            title = st.text_input("Title")
            author = st.text_input("Author")
            category = st.text_input("Category")
            quantity = st.number_input("Quantity", min_value=1, value=1)
            submit = st.form_submit_button("Add Book")
        if submit:
            if book_id and title and author:
                try:
                    add_book(book_id, title, author, category, int(quantity))
                    st.success("Book added successfully.")
                except Exception as e:
                    st.error(f"Failed to add book: {e}")
            else:
                st.warning("Please provide Book ID, Title, and Author.")

    st.markdown("---")
    books_df = get_all_books()

    categories = ["All Categories"] + sorted(books_df["category"].dropna().unique().tolist())
    category_filter = st.selectbox("Filter by Category", options=categories)
    search_query = st.text_input("Search books by title or author")

    if category_filter != "All Categories":
        books_df = books_df[books_df["category"] == category_filter]
    if search_query:
        books_df = books_df[books_df["title"].str.contains(search_query, case=False, na=False) | books_df["author"].str.contains(search_query, case=False, na=False)]

    st.markdown(f"<div class='category-banner'>Showing <strong>{category_filter}</strong> books</div>", unsafe_allow_html=True)
    st.subheader("Book Catalog")
    st.dataframe(books_df)

    with st.expander("Update or Delete Book"):
        selected = st.selectbox("Select Book ID", options=books_df["book_id"].tolist() if not books_df.empty else [])
        if selected:
            selected_row = books_df[books_df["book_id"] == selected].iloc[0]
            with st.form(key="book_action_form"):
                title = st.text_input("Title", value=selected_row["title"])
                author = st.text_input("Author", value=selected_row["author"])
                category = st.text_input("Category", value=selected_row["category"])
                quantity = st.number_input("Quantity", min_value=1, value=int(selected_row["quantity"]))
                update = st.form_submit_button("Update Book")
                delete = st.form_submit_button("Delete Book")
            if update:
                try:
                    update_book(selected, title, author, category, int(quantity))
                    st.success("Book updated successfully.")
                except Exception as e:
                    st.error(f"Failed to update book: {e}")
            if delete:
                try:
                    delete_book(selected)
                    st.success("Book deleted successfully.")
                except Exception as e:
                    st.error(f"Failed to delete book: {e}")
