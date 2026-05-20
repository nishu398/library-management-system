import streamlit as st
import plotly.express as px
from database import get_dashboard_metrics, get_recent_activities, report_most_issued_books, book_category_distribution, monthly_issue_trends


def dashboard_page():
    st.markdown(
        "<div class='dashboard-hero'><h2>Library Operations Dashboard</h2><p>High-level insights, smooth workflow, and instant library control from a single screen.</p></div>",
        unsafe_allow_html=True,
    )

    metrics = get_dashboard_metrics()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Books", metrics["total_books"])
    col2.metric("Total Students", metrics["total_students"])
    col3.metric("Issued Books", metrics["issued_books"])
    col4.metric("Available Books", metrics["available_books"])

    st.markdown("---")
    st.subheader("Recent Activity")
    activity_df = get_recent_activities(10)
    if not activity_df.empty:
        st.dataframe(activity_df)
    else:
        st.info("No issue or return activity found yet.")

    st.markdown("---")
    st.subheader("Analytics")

    issued_books = report_most_issued_books()
    if not issued_books.empty:
        fig1 = px.bar(issued_books, x="book_id", y="count", title="Most Issued Books", labels={"count": "Issue Count", "book_id": "Book ID"})
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("No issued book records to show.")

    category_dist = book_category_distribution()
    if not category_dist.empty:
        fig2 = px.pie(category_dist, values="count", names="category", title="Category-wise Book Distribution")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No book categories available yet.")

    monthly_trends = monthly_issue_trends()
    if not monthly_trends.empty:
        fig3 = px.line(monthly_trends, x="month", y="count", title="Monthly Issue Trends", markers=True)
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("No monthly issue trend data available.")
