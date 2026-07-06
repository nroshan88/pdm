import streamlit as st

def apply_theme():

    st.markdown("""

<style>

html,body{

background:#080B12;
color:white;

}

.main{

background:#080B12;

}

section[data-testid="stSidebar"]{

background:#101827;

}

div[data-testid="metric-container"]{

background:#131C2E;

border:1px solid #263550;

padding:18px;

border-radius:12px;

}

h1,h2,h3{

color:#4F8EF7;

}

</style>

""",unsafe_allow_html=True)


def page_header():

    left,right=st.columns([8,2])

    with left:

        st.title("Velistra")

        st.caption(
            "Enterprise Industrial AI Platform"
        )

    with right:

        st.success("System Online")


def footer():

    st.divider()

    st.caption(

        "Velistra Technologies • Enterprise Demo • Confidential"

    )