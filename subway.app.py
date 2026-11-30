import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import streamlit as st

인증키 = st.secrets["mykey"]

st.set_page_config(
    page_title="서울 지하철 승하차 인원 분석",
    page_icon="🚇",
    layout="wide",
)

st.markdown(
    """
    <style>
        /* 상단 여백 축소 및 전체 다크 배경 */
        .block-container {
            padding-top: 1.1rem !important;
            padding-bottom: 2rem !important;
        }
        [data-testid="stHeader"] {
            height: 2.2rem !important;
            background: rgba(11, 13, 18, 0.85) !important;
        }
        .stApp {
            background: linear-gradient(180deg, #0B0D12 0%, #11151E 100%);
            color: #F3F5F8;
        }

        /* 사이드바 스타일 */
        [data-testid="stSidebar"] {
            background-color: #0E1117;
            border-right: 1px solid #263147;
        }
        [data-testid="stSidebar"] > div:first-child {
            padding-top: 1.2rem !important;
        }
        [data-testid="stSidebar"] * {
            color: #F1F4F8;
        }

        /* 달력(date_input) 입력칸 및 팝업 글자 가독성 확보 */
        [data-testid="stDateInput"] input {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            background-color: #1B2230 !important;
            border: 1px solid #4A78D0 !important;
            font-weight: 600 !important;
        }
        [data-testid="stDateInput"] div[data-baseweb="input"] {
            background-color: #1B2230 !important;
            border-color: #4A78D0 !important;
        }
        [data-baseweb="popover"] * {
            color: #F3F5F8 !important;
        }
        [data-baseweb="calendar"] {
            background-color: #141923 !important;
            color: #F3F5F8 !important;
        }
        [data-baseweb="calendar"] button {
            color: #F3F5F8 !important;
        }
        [data-baseweb="calendar"] [aria-selected="true"] {
            background-color: #E03E36 !important;
            color: #FFFFFF !important;
        }

        /* 메인 타이틀 배너 (컴팩트하게 축소) */
        .hero-banner {
            background: linear-gradient(120deg, #2A1215 0%, #2B1A10 50%, #101D33 100%);
            border: 1px solid #3A4B6E;
            border-left: 5px solid #FF4B4B;
            border-radius: 12px;
            padding: 14px 20px;
            margin-bottom: 10px;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.4);
        }
        .hero-title {
            text-align: center;
            color: #FFFFFF;
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: -0.4px;
            margin: 0 0 4px 0;
        }
        .hero-subtitle {
            text-align: center;
            color: #FFD166;
            font-size: 0.9rem;
            margin: 0;
        }

        /* 프로젝트 설명서(Expander) 스타일 */
        [data-testid="stExpander"] {
            background: linear-gradient(90deg, #171B26 0%, #141A24 100%);
            border: 1px solid #2E3B55;
            border-left: 4px solid #F97316;
            border-radius: 10px;
            margin-bottom: 6px;
        }
        [data-testid="stExpander"] summary {
            color: #FFA94D !important;
            font-weight: 700;
        }
        .guide-box {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 10px;
            padding-top: 4px;
        }
        .guide-item {
            background-color: #0E121A;
            border: 1px solid #263147;
            border-radius: 8px;
            padding: 10px 12px;
            font-size: 0.88rem;
            line-height: 1.45;
            color: #E5E9F0;
        }
        .guide-tag-red {
            display: inline-block;
            background-color: rgba(239, 68, 68, 0.18);
            color: #FF6B6B;
            border: 1px solid rgba(239, 68, 68, 0.45);
            border-radius: 5px;
            padding: 1px 7px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-bottom: 5px;
        }
        .guide-tag-orange {
            display: inline-block;
            background-color: rgba(249, 115, 22, 0.18);
            color: #FFA94D;
            border: 1px solid rgba(249, 115, 22, 0.45);
            border-radius: 5px;
            padding: 1px 7px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-bottom: 5px;
        }
        .guide-tag-blue {
            display: inline-block;
            background-color: rgba(59, 130, 246, 0.18);
            color: #60A5FA;
            border: 1px solid rgba(59, 130, 246, 0.45);
            border-radius: 5px;
            padding: 1px 7px;
            font-size: 0.78rem;
            font-weight: 700;
            margin-bottom: 5px;
        }

        /* 섹션 헤더 */
        .section-header {
            color: #FFFFFF;
            font-size: 1.15rem;
            font-weight: 700;
            padding: 6px 12px;
            margin: 14px 0 10px 0;
            background: linear-gradient(90deg, #1A2234 0%, #12161F 100%);
            border-left: 4px solid #3B82F6;
            border-radius: 0 8px 8px 0;
        }

        /* 커스텀 통계 카드 (빨강 / 주황 / 파랑 액센트) */
        .stat-card-red {
            background-color: #131722;
            border: 1px solid #263147;
            border-top: 3px solid #EF4444;
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 8px;
        }
        .stat-card-orange {
            background-color: #131722;
            border: 1px solid #263147;