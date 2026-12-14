
import streamlit as st


def apply_styles():
    st.markdown("""
    <style>
    .block-container {
        max-width: 1150px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }

    .hero {
        background: linear-gradient(120deg, #087E8B, #16A6A0);
        border-radius: 22px;
        padding: 38px 32px;
        margin-bottom: 25px;
        color: white;
    }

    .hero h1 {
        color: white;
        font-size: clamp(1.9rem, 5vw, 3rem);
        margin: 0 0 12px 0;
    }

    .hero p {
        color: #F0FFFF;
        font-size: 1.05rem;
        margin: 0;
    }

    .eyebrow {
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 1.5px;
        margin-bottom: 10px;
        color: #FFEAAD;
    }

    .event-card {
        background: #FFFFFF;
        border: 1px solid #E1E9ED;
        border-radius: 18px;
        padding: 22px;
        margin-bottom: 16px;
        box-shadow: 0 4px 14px rgba(0,0,0,0.04);
        color: #23323B;
    }

    .event-card h3 {
        color: #183541;
        margin: 12px 0 16px 0;
        font-size: 1.3rem;
    }

    .event-details {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
        font-size: 0.94rem;
    }

    .event-details > div {
        overflow-wrap: anywhere;
    }

    .category-badge {
        display: inline-block;
        padding: 6px 12px;
        background: #E1F4F2;
        color: #087E8B;
        border-radius: 30px;
        font-size: 0.78rem;
        font-weight: 700;
    }

    .price-tag {
        font-size: 1.15rem;
        font-weight: 700;
        color: #087E8B;
        margin-top: 16px;
    }

    @media (max-width: 640px) {
        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }

        .hero {
            padding: 26px 20px;
        }

        .event-details {
            grid-template-columns: 1fr;
        }

        .event-card {
            padding: 18px;
        }
    }
    </style>
    """, unsafe_allow_html=True)
