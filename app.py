
import os
from datetime import datetime

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types


# =========================================================
# 1. CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="NOVA BANK | Digital Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

NAVY = "#10243A"
NAVY_LIGHT = "#1B3550"
GOLD = "#C5A46D"
IVORY = "#F5F3EE"
WHITE = "#FFFFFF"
TEXT = "#243447"
MUTED = "#7B8794"
GREEN = "#16856B"

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

PAGES = {
    "Tổng quan": "overview",
    "Tiết kiệm": "savings",
    "NOVA AI": "ai",
    "Lịch sử": "history",
    "Kiến thức": "guide"
}

PAGE_LABELS = list(PAGES.keys())
PAGE_VALUES = list(PAGES.values())


# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --navy: #10243A;
    --gold: #C5A46D;
    --ivory: #F5F3EE;
    --text: #243447;
}

.stApp {
    background: #F5F3EE;
    color: #243447;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1280px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

/* Hide default Streamlit menu */
#MainMenu, footer {
    visibility: hidden;
}

/* Top brand bar */
.brand-bar {
    background: #10243A;
    padding: 18px 28px;
    border-radius: 15px 15px 0 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.brand-name {
    font-size: 27px;
    color: white;
    font-weight: 800;
    letter-spacing: 4px;
}

.brand-dot {
    color: #C5A46D;
}

.brand-sub {
    color: #D7BD91;
    font-size: 9px;
    letter-spacing: 3px;
    margin-top: 3px;
}

.brand-right {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 2px;
}

/* Navigation */
div[role="radiogroup"] {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 0 0 14px 14px;
    padding: 12px 18px;
    margin-bottom: 25px;
}

div[role="radiogroup"] label {
    border-radius: 8px;
    padding: 8px 15px;
    transition: 0.2s;
}

div[role="radiogroup"] label:hover {
    background: #F5F3EE;
}

div[role="radiogroup"] label p {
    color: #10243A !important;
    font-size: 13px;
    font-weight: 600;
}

div[role="radiogroup"] label:has(input:checked) {
    background: #10243A;
}

div[role="radiogroup"] label:has(input:checked) p {
    color: white !important;
}

div[role="radiogroup"] > label > div:first-child {
    display: none;
}

/* Hero */
.hero {
    position: relative;
    overflow: hidden;
    border-radius: 20px;
    padding: 48px;
    min-height: 280px;
    background:
        linear-gradient(90deg,
            rgba(10,28,47,0.97),
            rgba(16,36,58,0.78) 60%,
            rgba(16,36,58,0.2)),
        url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1800&q=85");
    background-size: cover;
    background-position: center;
    box-shadow: 0 12px 30px rgba(16,36,58,0.12);
}

.hero-label {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 700;
}

.hero-title {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 43px;
    line-height: 1.2;
    margin: 15px 0;
}

.hero-description {
    color: #E0E7EF;
    font-size: 14px;
    max-width: 560px;
    line-height: 1.8;
}

.hero-bottom {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 22px;
}

/* Typography */
.section-title {
    color: #10243A;
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    font-weight: 600;
    margin-top: 25px;
}

.section-description {
    color: #7B8794;
    font-size: 13px;
    margin-bottom: 20px;
}

h1, h2, h3 {
    color: #10243A !important;
}

/* Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 15px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 14px;
    padding: 18px;
}

div[data-testid="stMetricLabel"] {
    color: #7B8794;
    font-size: 12px;
}

div[data-testid="stMetricValue"] {
    color: #10243A;
    font-weight: 700;
    font-size: 23px;
}

/* Inputs */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background: white;
    border-radius: 9px;
    border-color: #D8DDE3;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background: #10243A;
    color: white;
    border: 1px solid #10243A;
    border-radius: 9px;
    min-height: 43px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #C5A46D;
    border-color: #C5A46D;
    color: #10243A;
}

/* Clickable image cards */
.image-card {
    display: block;
    position: relative;
    height: 225px;
    border-radius: 15px;
    overflow: hidden;
    background-size: cover;
    background-position: center;
    text-decoration: none !important;
    transition: transform 0.25s ease, box-shadow 0.25s ease;
    box-shadow: 0 5px 18px rgba(16,36,58,0.12);
}

.image-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 26px rgba(16,36,58,0.2);
}

.image-card-overlay {
    position: absolute;
    inset: 0;
    padding: 22px;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    background: linear-gradient(
        0deg,
        rgba(8,24,40,0.95) 0%,
        rgba(8,24,40,0.12) 100%
    );
}

.image-card-tag {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 2px;
    font-weight: 700;
}

.image-card-title {
    color: white;
    font-size: 22px;
    font-weight: 700;
    margin-top: 6px;
}

.image-card-description {
    color: #E3E9EF;
    font-size: 12px;
    margin-top: 4px;
}

.image-card-link {
    color: #D7BD91;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-top: 13px;
}

/* Result card */
.result-card {
    background: linear-gradient(135deg,#10243A,#1B3550);
    padding: 28px;
    border-radius: 16px;
    color: white;
    margin-bottom: 20px;
    border: 1px solid rgba(197,164,109,0.5);
}

.result-label {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 2px;
}

.result-value {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 600;
    margin: 12px 0;
}

.result-note {
    color: #D9E2EC;
    font-size: 12px;
}

/* Chat */
div[data-testid="stChatMessage"] {
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 13px;
    padding: 12px;
}

/* Footer */
.footer {
    text-align: center;
    color: #929AA4;
    font-size: 10px;
    letter-spacing: 1.5px;
    padding: 30px 0 10px;
}

@media(max-width: 700px) {
    .hero {
        padding: 28px;
        min-height: 240px;
    }

    .hero-title {
        font-size: 30px;
    }

    .brand-right {
        display: none;
    }

    div[role="radiogroup"] {
        gap: 2px;
        padding: 8px;
    }

    div[role="radiogroup"] label {
        padding: 6px 8px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. HELPER FUNCTIONS
# =========================================================

def money(value):
    return f"{value:,.0f} VNĐ"


def convert_interest_rate(rate, unit):
    if unit == "%/năm":
        return rate
    if unit == "%/tháng":
        return rate * 12
    if unit == "%/ngày":
        return rate * 365
    return rate


def calculate_interest(principal, annual_rate, months):
    return principal * (annual_rate / 100) * (months / 12)


def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        key = ""

    return key or os.getenv("GEMINI_API_KEY", "")


def go_to(page):
    st.query_params["page"] = page
    st.rerun()


def make_card(image, tag, title, description, destination):
    return f"""
    <a class="image-card"
       href="?page={destination}"
       style="background-image:url('{image}');">
        <div class="image-card-overlay">
            <div class="image-card-tag">{tag}</div>
            <div class="image-card-title">{title}</div>
            <div class="image-card-description">{description}</div>
            <div class="image-card-link">KHÁM PHÁ NGAY ↗</div>
        </div>
    </a>
    """


# =========================================================
# 4. SESSION STATE
# =========================================================

if "calculation" not in st.session_state:
    st.session_state.calculation = None

if "history" not in st.session_state:
    st.session_state.history = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# =========================================================
# 5. HORIZONTAL NAVIGATION
# =========================================================

current_page = st.query_params.get("page", "overview")

if current_page not in PAGE_VALUES:
    current_page = "overview"

selected_index = PAGE_VALUES.index(current_page)

st.markdown("""
<div class="brand-bar">
    <div>
        <div class="brand-name">
            NOVA<span class="brand-dot">.</span>
        </div>
        <div class="brand-sub">DIGITAL BANKING</div>
    </div>
    <div class="brand-right">
        PRIVATE SAVINGS EXPERIENCE
    </div>
</div>
""", unsafe_allow_html=True)

selected_page = st.radio(
    "Điều hướng",
    PAGE_LABELS,
    index=selected_index,
    horizontal=True,
    label_visibility="collapsed",
    key="top_navigation"
)

selected_route = PAGES[selected_page]

if selected_route != current_page:
    st.query_params["page"] = selected_route
    st.rerun()


# =========================================================
# 6. HERO BANNER
# =========================================================

st.markdown("""
<div class="hero">
    <div class="hero-label">WELCOME TO NOVA BANK</div>
    <div class="hero-title">
        Banking with<br>Elegance & Confidence.
    </div>
    <div class="hero-description">
        Trải nghiệm quản lý tiền gửi tiết kiệm thông minh.
        Theo dõi khoản tiền của bạn với giao diện hiện đại,
        minh bạch và dễ sử dụng.
    </div>
    <div class="hero-bottom">
        SMART SAVING · BETTER TOMORROW
    </div>
</div>
""", unsafe_allow_html=True)


# =========================================================
# 7. OVERVIEW
# =========================================================

if selected_route == "overview":

    st.markdown(
        '<div class="section-title">Your Financial Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Tổng quan và truy cập nhanh các dịch vụ của NOVA BANK.'
        '</div>',
        unsafe_allow_html=True
    )

    if st.session_state.calculation:

        r = st.session_state.calculation

        c1, c2, c3 = st.columns(3)

        c1.metric("VỐN BAN ĐẦU", money(r["principal"]))
        c2.metric("LÃI DỰ KIẾN", money(r["term_interest"]))
        c3.metric("TỔNG TIỀN CUỐI KỲ", money(r["term_total"]))

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric("VỐN BAN ĐẦU", "Chưa có dữ liệu")
        c2.metric("LÃI DỰ KIẾN", "Chưa có dữ liệu")
        c3.metric("TỔNG TIỀN", "Chưa có dữ liệu")

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### Explore NOVA Services")

    st.caption(
        "Chọn một hình ảnh bên dưới để truy cập nhanh tiện ích."
    )

    # Clickable image cards
    col1, col2 = st.columns(2, gap="large")

    with col1:

        st.markdown(
            make_card(
                "https://images.unsplash.com/photo-1579621970563-ebec7560ff3e?auto=format&fit=crop&w=1000&q=85",
                "01 · SAVINGS",
                "Smart Savings",
                "Tính lãi suất và dự kiến khoản tiết kiệm.",
                "savings"
            ),
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            make_card(
                "https://images.unsplash.com/photo-1551434678-e076c223a692?auto=format&fit=crop&w=1000&q=85",
                "02 · ARTIFICIAL INTELLIGENCE",
                "NOVA AI Assistant",
                "Trợ lý thông minh giải đáp kiến thức tài chính.",
                "ai"
            ),
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    col3, col4 = st.columns(2, gap="large")

    with col3:

        st.markdown(
            make_card(
                "https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=1000&q=85",
                "03 · INSIGHTS",
                "Financial Insights",
                "Khám phá kiến thức và hướng dẫn tiết kiệm.",
                "guide"
            ),
            unsafe_allow_html=True
        )

    with col4:

        st.markdown(
            make_card(
                "https://images.unsplash.com/photo-1554224155-6726b3ff858f?auto=format&fit=crop&w=1000&q=85",
                "04 · TRACKING",
                "Savings History",
                "Theo dõi lại những lần tính toán của bạn.",
                "history"
            ),
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### Why NOVA BANK?")

    benefit1, benefit2, benefit3 = st.columns(3)

    with benefit1:
        with st.container(border=True):
            st.markdown("#### ◈ Smart Calculation")
            st.caption(
                "Hỗ trợ tính toán tiền lãi và tổng tiền dự kiến."
            )

    with benefit2:
        with st.container(border=True):
            st.markdown("#### ◈ AI Assistance")
            st.caption(
                "Giải thích các khái niệm và công thức tiết kiệm."
            )

    with benefit3:
        with st.container(border=True):
            st.markdown("#### ◈ Easy Tracking")
            st.caption(
                "Theo dõi lịch sử tính toán trong phiên sử dụng."
            )


# =========================================================
# 8. SAVINGS CALCULATOR
# =========================================================

elif selected_route == "savings":

    st.markdown(
        '<div class="section-title">Savings Calculator</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Tùy chỉnh khoản tiền gửi và ước tính lợi nhuận.'
        '</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1.05, 0.95], gap="large")

    with left:

        with st.container(border=True):

            st.markdown("### 01. Thông tin tiền gửi")

            with st.form("savings_form"):

                principal = st.number_input(
                    "Số tiền gửi (VNĐ)",
                    min_value=100000,
                    value=10000000,
                    step=1000000,
                    format="%d"
                )

                st.markdown("**Lãi suất có kỳ hạn**")

                term_rate = st.number_input(
                    "Lãi suất có kỳ hạn",
                    min_value=0.0,
                    value=5.0,
                    step=0.1,
                    format="%.2f"
                )

                term_unit = st.selectbox(
                    "Đơn vị lãi suất có kỳ hạn",
                    ["%/năm", "%/tháng", "%/ngày"]
                )

                st.markdown("**Lãi suất không kỳ hạn**")

                non_term_rate = st.number_input(
                    "Lãi suất không kỳ hạn",
                    min_value=0.0,
                    value=0.2,
                    step=0.1,
                    format="%.2f"
                )

                non_term_unit = st.selectbox(
                    "Đơn vị lãi suất không kỳ hạn",
                    ["%/năm", "%/tháng", "%/ngày"]
                )

                st.markdown("**Thời gian gửi**")

                term_months = st.selectbox(
                    "Kỳ hạn gửi",
                    [1, 2, 3, 6, 9, 12, 18, 24, 36],
                    index=5,
                    format_func=lambda x: f"{x} tháng"
                )

                submitted = st.form_submit_button(
                    "TÍNH TOÁN KHOẢN TIẾT KIỆM",
                    use_container_width=True
                )

            if submitted:

                annual_term_rate = convert_interest_rate(
                    term_rate, term_unit
                )

                annual_non_term_rate = convert_interest_rate(
                    non_term_rate, non_term_unit
                )

                term_interest = calculate_interest(
                    principal, annual_term_rate, term_months
                )

                non_term_interest = calculate_interest(
                    principal, annual_non_term_rate, term_months
                )

                result = {
                    "principal": principal,
                    "term_rate": term_rate,
                    "term_unit": term_unit,
                    "non_term_rate": non_term_rate,
                    "non_term_unit": non_term_unit,
                    "term_months": term_months,
                    "term_interest": term_interest,
                    "term_total": principal + term_interest,
                    "non_term_interest": non_term_interest,
                    "non_term_total": principal + non_term_interest,
                    "created_at": datetime.now().strftime(
                        "%d/%m/%Y %H:%M"
                    )
                }

                st.session_state.calculation = result
                st.session_state.history.insert(0, result)

                st.success("Tính toán thành công!")

    with right:

        st.markdown("### 02. Kết quả ước tính")

        if st.session_state.calculation:

            r = st.session_state.calculation

            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">
                    ESTIMATED MATURITY VALUE
                </div>
                <div class="result-value">
                    {money(r['term_total'])}
                </div>
                <div class="result-note">
                    Tổng số tiền dự kiến khi kết thúc kỳ hạn
                </div>
                <hr style="border-color:rgba(255,255,255,0.2)">
                <div style="display:flex;justify-content:space-between;
                            color:white;font-size:13px;margin-top:15px;">
                    <span>Tiền gốc</span>
                    <b>{money(r['principal'])}</b>
                </div>
                <div style="display:flex;justify-content:space-between;
                            color:white;font-size:13px;margin-top:12px;">
                    <span>Tiền lãi</span>
                    <b style="color:#D7BD91;">
                        {money(r['term_interest'])}
                    </b>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.metric(
                "LÃI SUẤT CÓ KỲ HẠN",
                f"{r['term_rate']:.2f} {r['term_unit']}"
            )

            st.metric(
                "KỲ HẠN GỬI",
                f"{r['term_months']} tháng"
            )

            st.markdown("**So sánh hai hình thức gửi**")

            comparison = pd.DataFrame({
                "Hình thức": [
                    "Có kỳ hạn",
                    "Không kỳ hạn"
                ],
                "Tiền lãi (VNĐ)": [
                    r["term_interest"],
                    r["non_term_interest"]
                ],
                "Tổng tiền (VNĐ)": [
                    r["term_total"],
                    r["non_term_total"]
                ]
            })

            st.dataframe(
                comparison,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "Hãy nhập thông tin khoản gửi để xem kết quả."
            )

    if st.session_state.calculation:

        r = st.session_state.calculation

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### 03. Biểu đồ so sánh")

        chart_data = pd.DataFrame({
            "Hình thức": ["Có kỳ hạn", "Không kỳ hạn"],
            "Tiền gốc": [r["principal"], r["principal"]],
            "Tiền lãi": [
                r["term_interest"],
                r["non_term_interest"]
            ]
        }).set_index("Hình thức")

        st.bar_chart(chart_data)

        st.warning(
            "Kết quả sử dụng phương pháp tính lãi đơn. "
            "Đây là công cụ học tập và tham khảo, không phải "
            "cam kết chi trả của ngân hàng. Cách tính lãi thực tế "
            "và chính sách rút trước hạn có thể khác."
        )


# =========================================================
# 9. NOVA AI ASSISTANT
# =========================================================

elif selected_route == "ai":

    st.markdown(
        '<div class="section-title">NOVA AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Trợ lý thông minh hỗ trợ giải thích kiến thức tiết kiệm.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="background:#10243A;padding:25px;
                border-radius:16px;margin-bottom:20px;">
        <div style="color:#D7BD91;font-size:11px;
                    letter-spacing:2px;">NOVA INTELLIGENCE</div>
        <div style="font-family:'Playfair Display',serif;
                    font-size:27px;color:white;margin-top:8px;">
            A smarter way to save.
        </div>
        <div style="color:#D9E2EC;font-size:13px;margin-top:8px;">
            Hãy đặt câu hỏi về lãi suất, tiền gửi và cách tính lợi nhuận.
        </div>
    </div>
    """, unsafe_allow_html=True)

    api_key = get_api_key()

    if not api_key:

        st.warning(
            "Chưa tìm thấy GEMINI_API_KEY. "
            "Vui lòng cấu hình API Key trong Streamlit Secrets."
        )

    else:

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Nhập câu hỏi cho NOVA AI..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            if st.session_state.calculation:

                r = st.session_state.calculation

                context = f"""
                Kết quả gần nhất:
                - Tiền gốc: {money(r['principal'])}
                - Kỳ hạn: {r['term_months']} tháng
                - Tiền lãi có kỳ hạn: {money(r['term_interest'])}
                - Tổng tiền có kỳ hạn: {money(r['term_total'])}
                - Lãi không kỳ hạn tham khảo:
                  {money(r['non_term_interest'])}
                """

            else:

                context = "Người dùng chưa thực hiện phép tính."

            system_instruction = f"""
            Bạn là NOVA AI, trợ lý kiến thức tài chính của NOVA BANK.

            Nhiệm vụ:
            - Trả lời bằng tiếng Việt.
            - Giải thích rõ ràng, dễ hiểu.
            - Hỗ trợ kiến thức về tiền gửi và lãi suất.
            - Không tự bịa lãi suất hoặc chính sách ngân hàng.
            - Không yêu cầu mật khẩu, OTP hoặc thông tin tài khoản.
            - Phân biệt thông tin tham khảo và chính sách thực tế.

            {context}
            """

            try:

                with st.chat_message("assistant"):

                    with st.spinner("NOVA AI đang xử lý..."):

                        client = genai.Client(api_key=api_key)

                        contents = []

                        for item in st.session_state.chat_history:

                            role = (
                                "model"
                                if item["role"] == "assistant"
                                else "user"
                            )

                            contents.append(
                                types.Content(
                                    role=role,
                                    parts=[
                                        types.Part.from_text(
                                            text=item["content"]
                                        )
                                    ]
                                )
                            )

                        response = client.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=contents,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                temperature=0.6
                            )
                        )

                        answer = response.text or (
                            "NOVA AI chưa thể tạo câu trả lời."
                        )

                        st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(
                    "Không thể kết nối Gemini. "
                    "Kiểm tra API Key, model hoặc hạn mức API."
                )

                st.caption(str(e))

        if st.button("Xóa lịch sử trò chuyện"):

            st.session_state.chat_history = []
            st.rerun()


# =========================================================
# 10. SAVINGS HISTORY
# =========================================================

elif selected_route == "history":

    st.markdown(
        '<div class="section-title">Savings History</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Theo dõi các lần tính toán trong phiên làm việc.'
        '</div>',
        unsafe_allow_html=True
    )

    if st.session_state.history:

        rows = []

        for item in st.session_state.history:

            rows.append({
                "Thời gian": item["created_at"],
                "Tiền gốc": money(item["principal"]),
                "Kỳ hạn": f"{item['term_months']} tháng",
                "Tiền lãi": money(item["term_interest"]),
                "Tổng tiền": money(item["term_total"])
            })

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

        if st.button("Xóa lịch sử tính toán"):

            st.session_state.history = []
            st.session_state.calculation = None
            st.rerun()

    else:

        st.info(
            "Chưa có dữ liệu lịch sử. "
            "Hãy thực hiện phép tính đầu tiên."
        )


# =========================================================
# 11. FINANCIAL KNOWLEDGE
# =========================================================

elif selected_route == "guide":

    st.markdown(
        '<div class="section-title">Financial Insights</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Tìm hiểu những kiến thức cơ bản về tiền gửi tiết kiệm.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("### 01. Kiến thức cơ bản")

    with st.expander("Tiền gửi tiết kiệm có kỳ hạn là gì?"):

        st.write(
            "Là hình thức gửi tiền trong một khoảng thời gian "
            "được thỏa thuận trước. Người gửi được hưởng lãi suất "
            "theo điều kiện của sản phẩm tiền gửi."
        )

    with st.expander("Tiền gửi không kỳ hạn là gì?"):

        st.write(
            "Là hình thức gửi tiền không cố định thời hạn. "
            "Lãi suất thường thấp hơn tiền gửi có kỳ hạn và "
            "được áp dụng theo quy định của ngân hàng."
        )

    with st.expander("Lãi đơn được tính như thế nào?"):

        st.write(
            "Tiền lãi = Tiền gốc × Lãi suất năm × Thời gian gửi (năm)."
        )

    with st.expander("Tại sao cần so sánh lãi suất?"):

        st.write(
            "So sánh lãi suất giúp người gửi hiểu sự khác biệt "
            "giữa các kỳ hạn và ước tính khoản lãi có thể nhận."
        )

    st.markdown("### 02. Công thức tính lãi")

    st.latex(
        r"I=P\\times r\\times t"
    )

    st.markdown("""
    Trong đó:

    - **I:** Tiền lãi.
    - **P:** Tiền gốc ban đầu.
    - **r:** Lãi suất năm ở dạng thập phân.
    - **t:** Thời gian gửi tính theo năm.
    """)

    st.markdown("### 03. Hướng dẫn sử dụng NOVA BANK")

    st.markdown("""
    1. Truy cập mục **Tiết kiệm**.
    2. Nhập số tiền gốc.
    3. Nhập lãi suất và đơn vị lãi suất.
    4. Chọn kỳ hạn gửi.
    5. Nhấn nút tính toán.
    6. Xem kết quả và biểu đồ so sánh.
    7. Truy cập **NOVA AI** nếu cần giải thích thêm.
    """)

    st.info(
        "Nội dung mang tính giáo dục và tham khảo, "
        "không thay thế thông tin chính thức từ ngân hàng."
    )


# =========================================================
# 12. FOOTER
# =========================================================

st.markdown("---")

st.markdown("""
<div class="footer">
    <div style="font-size:20px;color:#10243A;
                font-weight:800;letter-spacing:4px;">
        NOVA<span style="color:#C5A46D;">.</span>
    </div>
    <div style="margin-top:8px;">
        DIGITAL BANKING EXPERIENCE
    </div>
    <div style="margin-top:8px;">
        © 2026 NOVA BANK. ALL RIGHTS RESERVED.
    </div>
</div>
""", unsafe_allow_html=True)
