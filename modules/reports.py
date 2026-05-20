import streamlit as st
import pandas as pd
import io
import sys
import plotly.express as px
from database import get_issue_report, get_return_report, report_most_issued_books, book_category_distribution, monthly_issue_trends

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def reports_page():
    st.title("Reports & Analytics")
    st.write("Generate reports, download data, and review library trends.")

    issue_df = get_issue_report()
    return_df = get_return_report()

    st.subheader("Issued Books Report")
    st.dataframe(issue_df)
    csv1 = issue_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Issued Report CSV", data=csv1, file_name="issued_books_report.csv", mime="text/csv")

    st.subheader("Returned Books Report")
    st.dataframe(return_df)
    csv2 = return_df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Returned Report CSV", data=csv2, file_name="returned_books_report.csv", mime="text/csv")

    if REPORTLAB_AVAILABLE:
        if st.button("Generate Summary PDF"):
            buffer = create_summary_pdf(issue_df, return_df)
            st.download_button(
                label="Download PDF",
                data=buffer.getvalue(),
                file_name="library_summary_report.pdf",
                mime="application/pdf",
            )
    else:
        st.warning(
            "PDF export is unavailable because reportlab is not installed in the current Python interpreter. "
            f"Current interpreter: {sys.executable}. "
            "Install it with: python -m pip install reportlab"
        )

    st.markdown("---")
    st.subheader("Visual Analytics")

    issued_books = report_most_issued_books()
    if not issued_books.empty:
        fig1 = px.bar(issued_books, x="book_id", y="count", title="Most Issued Books")
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("No issued book trend data available.")

    category_dist = book_category_distribution()
    if not category_dist.empty:
        fig2 = px.pie(category_dist, values="count", names="category", title="Category-wise Book Distribution")
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No book category distribution data available.")

    monthly_trends = monthly_issue_trends()
    if not monthly_trends.empty:
        fig3 = px.line(monthly_trends, x="month", y="count", title="Monthly Issue Trends", markers=True)
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("No monthly issue trends available.")


def create_summary_pdf(issue_df: pd.DataFrame, return_df: pd.DataFrame) -> io.BytesIO:
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, height - 40, "Library Summary Report")
    c.setFont("Helvetica", 12)
    c.drawString(40, height - 70, f"Issued Records: {len(issue_df)}")
    c.drawString(40, height - 90, f"Returned Records: {len(return_df)}")

    y = height - 130
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Top 5 Issued Books")
    c.setFont("Helvetica", 10)
    y -= 20

    top_books = issue_df["book_id"].value_counts().head(5)
    for index, (book, count) in enumerate(top_books.items(), start=1):
        c.drawString(50, y, f"{index}. {book} - {count} issues")
        y -= 14
        if y < 80:
            c.showPage()
            y = height - 40

    if y < 120:
        c.showPage()
        y = height - 40

    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, "Return Activity")
    y -= 20
    c.setFont("Helvetica", 10)
    for index, row in return_df.head(8).iterrows():
        c.drawString(50, y, f"{row['book_id']} returned by {row['student_id']} on {row['return_date']}")
        y -= 14
        if y < 80:
            c.showPage()
            y = height - 40

    c.save()
    buffer.seek(0)
    return buffer
