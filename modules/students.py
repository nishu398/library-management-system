import streamlit as st
from database import add_student, get_all_students, update_student, delete_student


def students_page():
    st.title("Student Management")
    st.write("Add new students and manage existing student profiles.")

    with st.expander("Add New Student"):
        with st.form(key="add_student_form"):
            student_id = st.text_input("Student ID")
            name = st.text_input("Name")
            department = st.text_input("Department")
            phone = st.text_input("Phone Number")
            submit = st.form_submit_button("Add Student")
        if submit:
            if student_id and name:
                try:
                    add_student(student_id, name, department, phone)
                    st.success("Student added successfully.")
                except Exception as e:
                    st.error(f"Failed to add student: {e}")
            else:
                st.warning("Please provide Student ID and Name.")

    st.markdown("---")
    students_df = get_all_students()
    st.subheader("Student Directory")
    st.dataframe(students_df)

    with st.expander("Update or Delete Student"):
        selected = st.selectbox("Select Student ID", options=students_df["student_id"].tolist() if not students_df.empty else [])
        if selected:
            selected_row = students_df[students_df["student_id"] == selected].iloc[0]
            with st.form(key="student_action_form"):
                name = st.text_input("Name", value=selected_row["name"])
                department = st.text_input("Department", value=selected_row["department"])
                phone = st.text_input("Phone Number", value=selected_row["phone"])
                update = st.form_submit_button("Update Student")
                delete = st.form_submit_button("Delete Student")
            if update:
                try:
                    update_student(selected, name, department, phone)
                    st.success("Student updated successfully.")
                except Exception as e:
                    st.error(f"Failed to update student: {e}")
            if delete:
                try:
                    delete_student(selected)
                    st.success("Student deleted successfully.")
                except Exception as e:
                    st.error(f"Failed to delete student: {e}")
