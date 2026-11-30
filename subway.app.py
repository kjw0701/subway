import os
import matplotlib.font_manager as fm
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
            border-top: 3px solid #F97316;
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 8px;
        }
        .stat-card-blue {
            background-color: #131722;
            border: 1px solid #263147;
            border-top: 3px solid #3B82F6;
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 8px;
        }
        .stat-label {
            color: #CBD5E1;
            font-size: 0.86rem;
            font-weight: 600;
            margin-bottom: 4px;
        }
        .stat-value {
            color: #FFFFFF;
            font-size: 1.38rem;
            font-weight: 800;
        }

        /* 상위 3개 역 랭킹 카드 */
        .rank-card {
            background: linear-gradient(90deg, #161D2C 0%, #10141D 100%);
            border: 1px solid #27344D;
            border-radius: 10px;
            padding: 11px 16px;
            margin-bottom: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .rank-badge-1 {
            background-color: #DC2626;
            color: #FFFFFF;
            padding: 3px 10px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.82rem;
            margin-right: 10px;
        }
        .rank-badge-2 {
            background-color: #EA580C;
            color: #FFFFFF;
            padding: 3px 10px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.82rem;
            margin-right: 10px;
        }
        .rank-badge-3 {
            background-color: #2563EB;
            color: #FFFFFF;
            padding: 3px 10px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.82rem;
            margin-right: 10px;
        }
        .rank-station {
            color: #F8FAFC;
            font-weight: 700;
            font-size: 1rem;
        }
        .rank-total {
            color: #93C5FD;
            font-weight: 800;
            font-size: 1.02rem;
        }

        hr {
            border-color: #243047 !important;
            margin: 10px 0 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Matplotlib 한글 폰트 및 다크 테마 설정 (리눅스 나눔고딕 + 윈도우 맑은고딕 대응)
plt.rcParams["axes.unicode_minus"] = False
nanum_path = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
if os.path.exists(nanum_path):
    fm.fontManager.addfont(nanum_path)
    plt.rcParams["font.family"] = fm.FontProperties(fname=nanum_path).get_name()
else:
    plt.rcParams["font.family"] = "Malgun Gothic"

plt.rcParams["figure.facecolor"] = "#10141D"
plt.rcParams["axes.facecolor"] = "#141A26"
plt.rcParams["axes.edgecolor"] = "#3B4B6B"
plt.rcParams["axes.labelcolor"] = "#F1F5F9"
plt.rcParams["xtick.color"] = "#E2E8F0"
plt.rcParams["ytick.color"] = "#E2E8F0"
plt.rcParams["text.color"] = "#FFFFFF"

with st.sidebar:
    st.markdown("### 📅 조회 설정")
    selected_date = st.date_input("사용일자 선택")
    st.markdown("---")
    st.caption("빨강 · 주황 · 파랑 조합의 다크 대시보드입니다.")

use_ymd = selected_date.strftime("%Y%m%d")
formatted_date = f"{use_ymd[:4]}년 {use_ymd[4:6]}월 {use_ymd[6:8]}일"

st.markdown(
    f"""
    <div class="hero-banner">
        <h1 class="hero-title">서울 지하철 승하차 인원 분석</h1>
        <p class="hero-subtitle">선택 조회일: <strong>{formatted_date}</strong> · 서울시 열린데이터광장 카드 승하차 통계</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("📘 프로젝트 설명서", expanded=True):
    st.markdown(
        """
        <div class="guide-box">
            <div class="guide-item">
                <span class="guide-tag-red">01 · 데이터 수집</span><br>
                서울시 열린데이터광장 카드 지하철 승하차 통계 API를 활용해 선택한 날짜의 승하차 데이터를 조회합니다.
            </div>
            <div class="guide-item">
                <span class="guide-tag-orange">02 · 핵심 요약</span><br>
                수집된 데이터의 기본 정보와 총승객수 통계 요약 및 역명별 상위 3개 역 순위를 확인합니다.
            </div>
            <div class="guide-item">
                <span class="guide-tag-blue">03 · 복합 시각화</span><br>
                역명과 호선명을 기준으로 승하차 인원 상위 10개 항목의 막대·선 복합 그래프를 시각화합니다.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.divider()

url = f"http://openapi.seoul.go.kr:8088/{인증키}/json/CardSubwayStatsNew/1/1000/{use_ymd}"
response = requests.get(url)
data = response.json()

if (
    "CardSubwayStatsNew" not in data
    or "row" not in data["CardSubwayStatsNew"]
    or len(data["CardSubwayStatsNew"]["row"]) == 0
):
    st.warning("해당 사용일자의 데이터가 없습니다. 다른 날짜를 선택해주세요.")
    st.stop()

rows = data["CardSubwayStatsNew"]["row"]
df = pd.DataFrame(rows)
df["GTON_TNOPE"] = pd.to_numeric(df["GTON_TNOPE"], errors="coerce")
df["GTOFF_TNOPE"] = pd.to_numeric(df["GTOFF_TNOPE"], errors="coerce")

st.markdown('<div class="section-header">[데이터 기본 정보]</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    st.markdown(
        f"""
        <div class="stat-card-blue">
            <div class="stat-label">총 수집된 역/노선 수</div>
            <div class="stat-value">{len(df):,} 개</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"""
        <div class="stat-card-orange">
            <div class="stat-label">결측치</div>
            <div class="stat-value">{df.isnull().sum().sum():,} 개</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"""
        <div class="stat-card-red">
            <div class="stat-label">중복 행</div>
            <div class="stat-value">{df.duplicated().sum():,} 개</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

df["총승객수"] = df["GTON_TNOPE"] + df["GTOFF_TNOPE"]

st.markdown('<div class="section-header">[총승객수 통계 요약]</div>', unsafe_allow_html=True)
s1, s2, s3 = st.columns(3)
with s1:
    st.markdown(
        f"""
        <div class="stat-card-red">
            <div class="stat-label">최대 총승객수</div>
            <div class="stat-value">{df['총승객수'].max():,.0f} 명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s2:
    st.markdown(
        f"""
        <div class="stat-card-blue">
            <div class="stat-label">최소 총승객수</div>
            <div class="stat-value">{df['총승객수'].min():,.0f} 명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with s3:
    st.markdown(
        f"""
        <div class="stat-card-orange">
            <div class="stat-label">평균 총승객수</div>
            <div class="stat-value">{df['총승객수'].mean():,.0f} 명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

top3 = df.groupby("SBWY_STNS_NM")["총승객수"].sum().sort_values(ascending=False).head(3)
st.markdown('<div class="section-header">[역명별 총승객수 상위 3개 역]</div>', unsafe_allow_html=True)
badge_classes = {1: "rank-badge-1", 2: "rank-badge-2", 3: "rank-badge-3"}
for rank, (station, total) in enumerate(top3.items(), start=1):
    badge_cls = badge_classes.get(rank, "rank-badge-3")
    st.markdown(
        f"""
        <div class="rank-card">
            <div>
                <span class="{badge_cls}">{rank}위</span>
                <span class="rank-station">{station}</span>
            </div>
            <div class="rank-total">{total:,.0f}명</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

df["역명(호선명)"] = df["SBWY_STNS_NM"] + "(" + df["SBWY_ROUT_LN_NM"] + ")"
grouped = df.groupby("역명(호선명)", as_index=False)[["GTON_TNOPE", "GTOFF_TNOPE", "총승객수"]].sum()
top10 = grouped.sort_values(by="총승객수", ascending=False).head(10)

st.markdown(
    '<div class="section-header">[역명(호선명) 기준 승하차 인원 상위 10개 항목]</div>',
    unsafe_allow_html=True,
)

fig, ax1 = plt.subplots(figsize=(14, 7))

x = np.arange(len(top10))
bars = ax1.bar(
    x,
    top10["총승객수"],
    width=0.72,
    color="#2563EB",
    edgecolor="#93C5FD",
    linewidth=1.1,
    alpha=0.88,
    label="총승객수",
)
ax1.set_ylabel("총승객수", fontweight="bold")
ax1.yaxis.grid(True, linestyle="--", alpha=0.35, color="#64748B")
ax1.set_axisbelow(True)

ax2 = ax1.twinx()
ax2.set_facecolor("none")
line1 = ax2.plot(
    x,
    top10["GTON_TNOPE"],
    marker="o",
    markersize=7,
    linewidth=2.4,
    color="#EF4444",
    label="승차총승객수",
)
line2 = ax2.plot(
    x,
    top10["GTOFF_TNOPE"],
    marker="s",
    markersize=7,
    linewidth=2.4,
    color="#F97316",
    label="하차총승객수",
)
ax2.set_ylabel("승하차 승객수", fontweight="bold")
ax2.set_yticks(np.arange(0, 140001, 20000))
ax2.set_ylim(0, 140000)
ax2.spines["top"].set_visible(False)
ax1.spines["top"].set_visible(False)

ax1.set_xticks(x)
ax1.set_xticklabels(top10["역명(호선명)"], rotation=45, ha="right")

handles1, labels1 = ax1.get_legend_handles_labels()
handles2, labels2 = ax2.get_legend_handles_labels()
legend = ax1.legend(
    handles1 + handles2,
    labels1 + labels2,
    loc="upper right",
    facecolor="#111622",
    edgecolor="#3B82F6",
    labelcolor="#FFFFFF",
)

plt.title(
    f"[{formatted_date}] 지하철 역명(호선명) 기준 승하차 인원 상위 10개 항목",
    fontsize=14,
    fontweight="bold",
    pad=14,
    color="#FFFFFF",
)

plt.tight_layout()
st.pyplot(fig)
