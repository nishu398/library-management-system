import streamlit as st


def login_page(on_login):
    st.markdown(
        """
        <div class='login-hero'>
            <div class='login-hero-text'>
                <div class='login-hero-badge'>Library Manager</div>
                <h1>Welcome back, Admin</h1>
                <p>Securely access your complete library dashboard with one elegant login experience.</p>
            </div>
            <div class='login-hero-graphic'>
                <div class='book-stack'></div>
                <div class='book-stack book-stack--alt'></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='login-box'>", unsafe_allow_html=True)
        st.markdown("<h2>Admin Sign In</h2>", unsafe_allow_html=True)
        with st.form(key="login_form"):
            username = st.text_input("Username", value="admin")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
        if submit:
            on_login(username, password)
        st.markdown("</div>", unsafe_allow_html=True)
