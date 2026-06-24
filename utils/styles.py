import streamlit as st


def apply_global_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --bg: #f7f8fb;
            --panel: #ffffff;
            --ink: #172033;
            --muted: #667085;
            --line: #e4e7ec;
            --accent: #0f766e;
            --accent-2: #2563eb;
        }
        .stApp { background: var(--bg); color: var(--ink); }
        [data-testid="stSidebar"] {
            background: #101828;
            color: #ffffff;
        }
        [data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span {
            color: #e6eaf2;
        }
        .block-container {
            padding-top: 2rem;
            max-width: 1360px;
        }
        h1, h2, h3 { letter-spacing: 0; color: var(--ink); }
        .auth-shell {
            max-width: 560px;
            margin: 6vh auto 0;
            padding: 28px;
            background: #ffffff;
            border: 1px solid var(--line);
            border-radius: 8px;
            box-shadow: 0 18px 60px rgba(16, 24, 40, 0.08);
        }
        .kpi-card {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: 18px 18px 16px;
            min-height: 112px;
            box-shadow: 0 8px 24px rgba(16, 24, 40, 0.05);
        }
        .kpi-card span {
            display: block;
            color: var(--muted);
            font-size: 0.86rem;
            margin-bottom: 10px;
        }
        .kpi-card strong {
            display: block;
            color: var(--ink);
            font-size: 1.65rem;
            line-height: 1.15;
            overflow-wrap: anywhere;
        }
        .kpi-delta {
            margin-top: 8px;
            color: var(--accent) !important;
            font-weight: 600;
        }
        div.stButton > button, div.stDownloadButton > button {
            border-radius: 6px;
            min-height: 42px;
            font-weight: 650;
        }
        [data-testid="stDataFrame"] {
            border: 1px solid var(--line);
            border-radius: 8px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
