
import os
import re
import html
import textwrap
from datetime import datetime

import pandas as pd
import streamlit as st

# Google Gemini
try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


# =========================================================
# 1. CẤU HÌNH ỨNG DỤNG
# =========================================================

st.set_page_config(
    page_title="NOVA BANK | Digital Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

NAVY = "#10243A"
GOLD = "#C5A46D"
CREAM = "#F5F3EE"

# Có thể đổi model trong secrets.toml
GEMINI_MODEL = "gemini-2.5-flash"


# =========================================================
# 2. HÀM HIỂN THỊ HTML
# =========================================================

def render_html(content):
    """
    Dùng st.html() để hiển thị HTML trực tiếp.
    Không dùng st.markdown() cho các khối HTML.
    """
    content = textwrap.dedent(content).strip()

    # Loại bỏ khoảng trắng đầu dòng còn sót
    content = re.sub(r"(?m)^[ \t]+", "", content)

    st.html(content)


def money(value):
    return f"{value:,.0f} VNĐ"


def safe_text(value):
    return html.escape(str(value))


# =========================================================
# 3. CSS TOÀN BỘ ỨNG DỤNG
# =========================================================

render_html("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --navy: #10243A;
    --navy-light: #1B3550;
    --gold: #C5A46D;
    --cream: #F5F3EE;
    --white: #FFFFFF;
    --text: #243447;
    --muted: #7B8794;
    --border: #E4E0D8;
}

.stApp {
    background: var(--cream);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1350px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

#MainMenu,
footer {
    visibility: hidden;
}

/* HEADER */

.nova-header {
    width: 100%;
    min-height: 120px;
    box-sizing: border-box;
    background: var(--navy);
    border-radius: 14px 14px 0 0;
    padding: 25px 38px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.nova-logo {
    color: white;
    font-size: 35px;
    font-weight: 800;
    letter-spacing: 7px;
}

.nova-logo span {
    color: var(--gold);
}

.nova-caption {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 4px;
    margin-top: 8px;
}

.nova-header-right {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 600;
}

/* NAVIGATION */

div[role="radiogroup"] {
    width: 100%;
    box-sizing: border-box;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    background: white;
    padding: 14px 20px;
    border: 1px solid var(--border);
    border-radius: 0 0 14px 14px;
    margin-bottom: 35px;
}

div[role="radiogroup"] label {
    padding: 10px 17px;
    border-radius: 9px;
}

div[role="radiogroup"] label p {
    color: var(--navy) !important;
    font-size: 13px;
    font-weight: 600;
}

div[role="radiogroup"] label:has(input:checked) {
    background: var(--navy);
}

div[role="radiogroup"] label:has(input:checked) p {
    color: white !important;
}

div[role="radiogroup"] > label > div:first-child {
    display: none;
}

/* PAGE TITLES */

.page-title {
    color: var(--navy);
    font-family: 'Playfair Display', serif;
    font-size: 37px;
    font-weight: 600;
    line-height: 1.3;
    margin-bottom: 10px;
}

.page-subtitle {
    color: var(--muted);
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 28px;
}

.section-title {
    color: var(--navy);
    font-size: 22px;
    font-weight: 700;
    margin-bottom: 18px;
}

/* HERO */

.nova-hero {
    min-height: 310px;
    box-sizing: border-box;
    border-radius: 14px;
    padding: 48px;
    margin-bottom: 38px;

    background:
        linear-gradient(
            90deg,
            rgba(16,36,58,0.96),
            rgba(16,36,58,0.62)
        ),
        url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1800&q=85");

    background-size: cover;
    background-position: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.hero-label {
    color: var(--gold);
    font-size: 11px;
    letter-spacing: 4px;
    font-weight: 700;
}

.hero-title {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 48px;
    line-height: 1.2;
    margin-top: 15px;
}

.hero-text {
    color: #E0E6ED;
    font-size: 15px;
    line-height: 1.9;
    max-width: 670px;
    margin-top: 15px;
}

/* OVERVIEW CARDS */

.overview-card {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 245px;
    height: 100%;
    box-sizing: border-box;
    padding: 27px;

    background: white;
    border: 1px solid var(--border);
    border-radius: 13px;

    text-decoration: none !important;
    transition: all 0.25s ease;
    margin-bottom: 18px;
}

.overview-card:hover {
    border-color: var(--gold);
    background: #FBFAF7;
    transform: translateY(-4px);
    box-shadow: 0 10px 25px rgba(16,36,58,0.08);
}

.overview-card h2 {
    color: var(--navy) !important;
    font-size: 22px;
    font-weight: 700;
    margin: 0 0 15px 0;
}

.overview-card p {
    color: #526171;
    font-size: 14px;
    line-height: 1.8;
    margin-bottom: 22px;
}

.card-action {
    display: block;
    width: 100%;
    box-sizing: border-box;
    background: var(--navy);
    color: white;
    text-align: center;
    padding: 14px;
    border-radius: 9px;
    font-weight: 600;
    font-size: 14px;
    margin-top: auto;
}

.overview-card:hover .card-action {
    background: var(--gold);
    color: var(--navy);
}

/* CALCULATOR */

.calculator-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 28px;
    margin-bottom: 24px;
}

.calculator-result {
    background: linear-gradient(120deg, var(--navy), var(--navy-light));
    border-radius: 14px;
    padding: 32px;
    color: white;
    margin-top: 22px;
    box-sizing: border-box;
    width: 100%;
}

.result-label {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 600;
}

.result-number {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 36px;
    font-weight: 600;
    margin: 12px 0;
    overflow-wrap: anywhere;
}

.result-caption {
    color: #D9E2EC;
    font-size: 13px;
}

.result-row {
    display: flex;
    justify-content: space-between;
    gap: 15px;
    color: white;
    font-size: 14px;
    margin-top: 15px;
}

.result-row span {
    color: #D9E2EC;
}

/* INFO CARDS */

.info-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 22px;
    height: 100%;
    box-sizing: border-box;
}

.info-title {
    color: var(--navy);
    font-weight: 700;
    font-size: 17px;
}

.info-text {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.8;
    margin-top: 10px;
}

/* CHAT */

.chat-intro {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 20px;
}

.chat-intro h3 {
    color: var(--navy);
    margin-top: 0;
}

/* FOOTER */

.nova-footer {
    border-top: 1px solid var(--border);
    margin-top: 45px;
    padding-top: 25px;
    text-align: center;
    color: #929AA4;
    font-size: 10px;
    letter-spacing: 1.5px;
}

.footer-logo {
    font-size: 25px;
    color: var(--navy);
    font-weight: 800;
    letter-spacing: 6px;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: var(--navy);
    color: white;
    border: 1px solid var(--navy);
    border-radius: 8px;
    min-height: 44px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--gold);
    color: var(--navy);
    border-color: var(--gold);
}

/* INPUTS */

div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background: white;
    border-radius: 8px;
}

/* MOBILE */

@media(max-width: 700px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .nova-header {
        padding: 20px;
        min-height: 90px;
    }

    .nova-logo {
        font-size: 27px;
    }

    .nova-header-right {
        display: none;
    }

    .nova-hero {
        padding: 25px;
        min-height: 245px;
    }

    .hero-title {
        font-size: 34px;
    }

    .page-title {
        font-size: 29px;
    }

    .overview-card {
        min-height: 215px;
        padding: 20px;
    }

    .calculator-card {
        padding: 17px;
    }

    .result-number {
        font-size: 27px;
    }

    div[role="radiogroup"] {
        gap: 3px;
        padding: 8px;
    }

    div[role="radiogroup"] label {
        padding: 8px;
    }
}

</style>
""")


# =========================================================
# 4. SESSION STATE
# =========================================================

defaults = {
    "history": [],
    "latest_result": None,
    "chat_history": [],
    "calculation_counter": 0
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# 5. HÀM TÍNH LÃI
# =========================================================

def annual_rate(rate, unit):
    """
    Quy đổi lãi suất về %/năm.
    """
    if unit == "%/năm":
        return rate

    if unit == "%/tháng":
        return rate * 12

    if unit == "%/ngày":
        return rate * 365

    return rate


def calculate_interest(principal, rate, months):
    """
    Công thức lãi đơn theo số tháng:
    I = P x r x n / 12
    """
    interest = principal * (rate / 100) * months / 12
    total = principal + interest

    return interest, total


def calculate_non_term_interest(principal, rate, months):
    """
    Ước tính tiền lãi không kỳ hạn theo lãi suất năm.
    """
    days = months * 365 / 12
    interest = principal * (rate / 100) * days / 365
    total = principal + interest

    return interest, total


def save_calculation(data):
    st.session_state.latest_result = data
    st.session_state.history.insert(0, data)
    st.session_state.calculation_counter += 1


# =========================================================
# 6. HÀM GEMINI
# =========================================================

def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
        if key:
            return key
    except Exception:
        pass

    return os.getenv("GEMINI_API_KEY", "")


def ask_gemini(question):
    api_key = get_api_key()

    if not api_key:
        raise ValueError(
            "Chưa cấu hình GEMINI_API_KEY."
        )

    if not GEMINI_AVAILABLE:
        raise ImportError(
            "Chưa cài thư viện google-genai."
        )

    client = genai.Client(api_key=api_key)

    result = st.session_state.latest_result

    if result:
        context = f"""
        Kết quả tính toán gần nhất:
        Tiền gốc: {money(result["principal"])}
        Lãi suất có kỳ hạn: {result["term_rate"]}%/năm
        Lãi suất không kỳ hạn: {result["non_term_rate"]}%/năm
        Kỳ hạn: {result["months"]} tháng
        Tiền lãi có kỳ hạn: {money(result["term_interest"])}
        Tổng tiền có kỳ hạn: {money(result["term_total"])}
        """
    else:
        context = "Người dùng chưa thực hiện tính toán."

    system_instruction = f"""
    Bạn là NOVA AI, trợ lý kiến thức tiết kiệm của NOVA BANK.

    Nhiệm vụ:
    - Trả lời bằng tiếng Việt.
    - Giải thích dễ hiểu, lịch sự và rõ ràng.
    - Hỗ trợ kiến thức về lãi suất và tiền gửi.
    - Giải thích công thức tính lãi.
    - Không tự bịa lãi suất của ngân hàng.
    - Không cam kết lợi nhuận.
    - Không yêu cầu mật khẩu, OTP hoặc thông tin nhạy cảm.

    Dữ liệu tính toán của người dùng:
    {context}
    """

    contents = []

    # Lịch sử trước câu hỏi hiện tại
    for message in st.session_state.chat_history:
        role = (
            "model"
            if message["role"] == "assistant"
            else "user"
        )

        contents.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(
                        text=message["content"]
                    )
                ]
            )
        )

    # Câu hỏi hiện tại
    contents.append(
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text=question)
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

    return response.text or "NOVA AI chưa tạo được câu trả lời."


# =========================================================
# 7. HEADER
# =========================================================

render_html("""
<div class="nova-header">
    <div>
        <div class="nova-logo">
            NOVA<span>.</span>
        </div>

        <div class="nova-caption">
            DIGITAL BANKING
        </div>
    </div>

    <div class="nova-header-right">
        SMART SAVINGS EXPERIENCE
    </div>
</div>
""")


# =========================================================
# 8. THANH ĐIỀU HƯỚNG
# =========================================================

pages = {
    "Tổng quan": "overview",
    "Tính lãi tiết kiệm": "calculator",
    "NOVA AI": "ai",
    "Lịch sử": "history",
    "Kiến thức": "guide"
}

current_page = st.query_params.get("page", "overview")

if current_page not in pages.values():
    current_page = "overview"

current_label = next(
    label
    for label, value in pages.items()
    if value == current_page
)

selected_page = st.radio(
    "Điều hướng",
    list(pages.keys()),
    index=list(pages.keys()).index(current_label),
    horizontal=True,
    label_visibility="collapsed",
    key="nova_navigation"
)

route = pages[selected_page]

if route != current_page:
    st.query_params["page"] = route
    st.rerun()


# =========================================================
# 9. TRANG TỔNG QUAN
# =========================================================

if route == "overview":

    render_html("""
    <div class="nova-hero">

        <div class="hero-label">
            WELCOME TO NOVA BANK
        </div>

        <div class="hero-title">
            Save Smarter.<br>
            Live Better.
        </div>

        <div class="hero-text">
            NOVA BANK mang đến trải nghiệm tính toán tiền gửi
            tiết kiệm đơn giản, trực quan và hiện đại.
            Khám phá các tiện ích để hiểu rõ hơn về khoản
            tiền tiết kiệm của bạn.
        </div>

    </div>

    <div class="page-title">
        Chào mừng đến với NOVA BANK
    </div>

    <div class="page-subtitle">
        Khám phá các tiện ích quản lý và tìm hiểu tiền gửi tiết kiệm.
    </div>
    """)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_html("""
        <a href="?page=calculator" class="overview-card">
            <div>
                <h2>◇ Tính lãi tiết kiệm</h2>
                <p>
                    Nhập số tiền gửi, lãi suất và kỳ hạn để
                    ước tính tiền lãi và tổng tiền nhận được
                    khi đến hạn.
                </p>
            </div>
            <div class="card-action">
                Mở công cụ tính lãi →
            </div>
        </a>
        """)

    with col2:
        render_html("""
        <a href="?page=ai" class="overview-card">
            <div>
                <h2>◇ NOVA AI Assistant</h2>
                <p>
                    Trò chuyện với trợ lý AI để tìm hiểu
                    công thức, lãi suất và kiến thức
                    tiết kiệm cơ bản.
                </p>
            </div>
            <div class="card-action">
                Trò chuyện với NOVA AI →
            </div>
        </a>
        """)

    col3, col4 = st.columns(2, gap="large")

    with col3:
        render_html("""
        <a href="?page=history" class="overview-card">
            <div>
                <h2>◇ Lịch sử tính toán</h2>
                <p>
                    Theo dõi và xem lại các kết quả tính toán
                    tiền gửi trong phiên làm việc hiện tại.
                </p>
            </div>
            <div class="card-action">
                Xem lịch sử →
            </div>
        </a>
        """)

    with col4:
        render_html("""
        <a href="?page=guide" class="overview-card">
            <div>
                <h2>◇ Kiến thức tài chính</h2>
                <p>
                    Tìm hiểu lãi suất, tiền gửi có kỳ hạn,
                    tiền gửi không kỳ hạn và công thức tính lãi.
                </p>
            </div>
            <div class="card-action">
                Khám phá kiến thức →
            </div>
        </a>
        """)

    # Kết quả gần nhất
    if st.session_state.latest_result:

        result = st.session_state.latest_result

        st.markdown("### Kết quả tính toán gần nhất")

        c1, c2 = st.columns(2)

        c1.metric(
            "Tiền lãi có kỳ hạn",
            money(result["term_interest"])
        )

        c2.metric(
            "Tổng tiền đến hạn",
            money(result["term_total"])
        )


# =========================================================
# 10. TRANG TÍNH LÃI
# =========================================================

elif route == "calculator":

    render_html("""
    <div class="page-title">
        Công cụ tính lãi tiền gửi tiết kiệm
    </div>

    <div class="page-subtitle">
        Tính toán và so sánh tiền lãi giữa hình thức gửi có kỳ hạn
        và không kỳ hạn.
    </div>

    <div class="section-title">
        Thông tin khoản tiền gửi
    </div>
    """)

    with st.container(border=True):

        with st.form("nova_calculator_form"):

            principal = st.number_input(
                "Số tiền gửi (VNĐ)",
                min_value=0,
                value=50000000,
                step=1000000,
                format="%d"
            )

            st.markdown("#### Lãi suất có kỳ hạn")

            c1, c2 = st.columns(2)

            with c1:
                term_rate_input = st.number_input(
                    "Lãi suất có kỳ hạn",
                    min_value=0.0,
                    value=6.0,
                    step=0.1,
                    format="%.2f"
                )

            with c2:
                term_unit = st.selectbox(
                    "Đơn vị lãi suất có kỳ hạn",
                    ["%/năm", "%/tháng", "%/ngày"],
                    key="term_unit"
                )

            st.markdown("#### Lãi suất không kỳ hạn")

            c3, c4 = st.columns(2)

            with c3:
                non_term_rate_input = st.number_input(
                    "Lãi suất không kỳ hạn",
                    min_value=0.0,
                    value=0.2,
                    step=0.05,
                    format="%.2f"
                )

            with c4:
                non_term_unit = st.selectbox(
                    "Đơn vị lãi suất không kỳ hạn",
                    ["%/năm", "%/tháng", "%/ngày"],
                    key="non_term_unit"
                )

            months = st.selectbox(
                "Kỳ hạn gửi",
                [1, 2, 3, 6, 9, 12, 18, 24, 36],
                index=5,
                format_func=lambda x: f"{x} tháng"
            )

            submitted = st.form_submit_button(
                "TÍNH TIỀN GỬI",
                use_container_width=True
            )

        if submitted:

            if principal <= 0:
                st.error("Vui lòng nhập số tiền gửi lớn hơn 0.")

            else:

                term_rate = annual_rate(
                    term_rate_input,
                    term_unit
                )

                non_term_rate = annual_rate(
                    non_term_rate_input,
                    non_term_unit
                )

                term_interest, term_total = calculate_interest(
                    principal,
                    term_rate,
                    months
                )

                non_term_interest, non_term_total = calculate_non_term_interest(
                    principal,
                    non_term_rate,
                    months
                )

                difference = term_interest - non_term_interest

                result = {
                    "principal": principal,
                    "term_rate": round(term_rate, 6),
                    "non_term_rate": round(non_term_rate, 6),
                    "months": months,
                    "term_interest": term_interest,
                    "term_total": term_total,
                    "non_term_interest": non_term_interest,
                    "non_term_total": non_term_total,
                    "difference": difference,
                    "date": datetime.now().strftime("%d/%m/%Y %H:%M")
                }

                save_calculation(result)

                st.success("Tính toán thành công!")


    # Hiển thị kết quả mới nhất
    result = st.session_state.latest_result

    if result:

        st.markdown("### Kết quả tính toán")

        render_html(f"""
        <div class="calculator-result">

            <div class="result-label">
                TỔNG TIỀN CÓ KỲ HẠN DỰ KIẾN
            </div>

            <div class="result-number">
                {money(result["term_total"])}
            </div>

            <div class="result-caption">
                Bao gồm tiền gốc và tiền lãi dự kiến
            </div>

            <hr style="border-color:rgba(255,255,255,0.2);margin:25px 0;">

            <div class="result-row">
                <span>Số tiền gốc ban đầu</span>
                <b>{money(result["principal"])}</b>
            </div>

            <div class="result-row">
                <span>Lãi suất có kỳ hạn</span>
                <b>{result["term_rate"]:.2f}%/năm</b>
            </div>

            <div class="result-row">
                <span>Kỳ hạn gửi</span>
                <b>{result["months"]} tháng</b>
            </div>

            <div class="result-row">
                <span>Tiền lãi có kỳ hạn</span>
                <b>{money(result["term_interest"])}</b>
            </div>

            <hr style="border-color:rgba(255,255,255,0.2);margin:25px 0;">

            <div class="result-label">
                SO SÁNH VỚI HÌNH THỨC KHÔNG KỲ HẠN
            </div>

            <div class="result-row">
                <span>Tiền lãi không kỳ hạn</span>
                <b>{money(result["non_term_interest"])}</b>
            </div>

            <div class="result-row">
                <span>Tổng tiền không kỳ hạn</span>
                <b>{money(result["non_term_total"])}</b>
            </div>

            <div class="result-row">
                <span>Chênh lệch tiền lãi</span>
                <b>{money(result["difference"])}</b>
            </div>

            <div class="result-row">
                <span>Thời gian tính toán</span>
                <b>{safe_text(result["date"])}</b>
            </div>

        </div>
        """)

        st.markdown("### Bảng so sánh")

        comparison = pd.DataFrame([
            {
                "Hình thức": "Có kỳ hạn",
                "Lãi suất (%/năm)": result["term_rate"],
                "Tiền gốc": result["principal"],
                "Tiền lãi": result["term_interest"],
                "Tổng tiền": result["term_total"]
            },
            {
                "Hình thức": "Không kỳ hạn",
                "Lãi suất (%/năm)": result["non_term_rate"],
                "Tiền gốc": result["principal"],
                "Tiền lãi": result["non_term_interest"],
                "Tổng tiền": result["non_term_total"]
            }
        ])

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

        csv_data = comparison.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "↓ Tải kết quả CSV",
            data=csv_data,
            file_name="NOVA_BANK_calculation.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Nhập thông tin khoản tiền gửi và nhấn "
            "'TÍNH TIỀN GỬI' để xem kết quả."
        )

    st.divider()

    st.markdown("### Công thức tính lãi")

    st.latex(
        r"I=P\times\frac{r}{100}\times\frac{n}{12}"
    )

    st.markdown("""
    - **I:** Tiền lãi.
    - **P:** Số tiền gửi ban đầu.
    - **r:** Lãi suất năm (%).
    - **n:** Số tháng gửi.
    """)

    with st.expander("Xem ví dụ minh họa"):

        st.write(
            "Gửi 50.000.000 VNĐ trong 12 tháng "
            "với lãi suất 6%/năm."
        )

        st.latex(
            r"I=50.000.000\times\frac{6}{100}\times\frac{12}{12}"
        )

        st.success(
            "Tiền lãi dự kiến: 3.000.000 VNĐ. "
            "Tổng tiền: 53.000.000 VNĐ."
        )

    st.warning(
        "Đây là công cụ ước tính theo lãi đơn. "
        "Phần so sánh không kỳ hạn chỉ mang tính minh họa, "
        "không mô phỏng chính sách rút trước hạn của từng ngân hàng. "
        "Kết quả thực tế có thể khác do cách tính ngày, "
        "lịch trả lãi và điều kiện sản phẩm."
    )


# =========================================================
# 11. TRANG NOVA AI
# =========================================================

elif route == "ai":

    render_html("""
    <div class="page-title">
        NOVA AI Assistant
    </div>

    <div class="page-subtitle">
        Trợ lý AI hỗ trợ giải đáp kiến thức và công thức
        liên quan đến tiền gửi tiết kiệm.
    </div>

    <div class="chat-intro">
        <h3>✦ Xin chào, tôi là NOVA AI</h3>
        <p>
            Tôi có thể giúp bạn tìm hiểu về lãi suất,
            cách tính tiền gửi và các khái niệm tài chính cơ bản.
        </p>
    </div>
    """)

    api_key = get_api_key()

    if not GEMINI_AVAILABLE:

        st.error(
            "Chưa cài thư viện google-genai. "
            "Hãy chạy pip install -r requirements.txt."
        )

    elif not api_key:

        st.warning(
            "Bạn chưa cấu hình GEMINI_API_KEY. "
            "Hãy thêm API Key vào .streamlit/secrets.toml."
        )

    else:

        # Hiển thị lịch sử hội thoại
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Nhập câu hỏi của bạn..."
        )

        if question:

            with st.chat_message("user"):
                st.markdown(question)

            try:

                with st.chat_message("assistant"):

                    with st.spinner("NOVA AI đang suy nghĩ..."):

                        answer = ask_gemini(question)

                        st.markdown(answer)

                # Chỉ lưu câu hỏi và câu trả lời khi API thành công
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": question
                })

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:

                st.error(
                    "Không thể kết nối NOVA AI. "
                    "Vui lòng kiểm tra API Key, model và hạn mức API."
                )

                st.caption(str(error))

    if st.button("🗑 Xóa lịch sử trò chuyện"):

        st.session_state.chat_history = []
        st.rerun()


# =========================================================
# 12. TRANG LỊCH SỬ
# =========================================================

elif route == "history":

    render_html("""
    <div class="page-title">
        Lịch sử tính toán
    </div>

    <div class="page-subtitle">
        Theo dõi và xem lại các kết quả tính toán
        trong phiên sử dụng hiện tại.
    </div>
    """)

    if st.session_state.history:

        history_data = []

        for item in st.session_state.history:

            history_data.append({
                "Thời gian": item["date"],
                "Tiền gốc": money(item["principal"]),
                "Lãi suất có kỳ hạn": f'{item["term_rate"]:.2f}%/năm',
                "Lãi suất không kỳ hạn": f'{item["non_term_rate"]:.2f}%/năm',
                "Kỳ hạn": f'{item["months"]} tháng',
                "Lãi có kỳ hạn": money(item["term_interest"]),
                "Tổng tiền": money(item["term_total"])
            })

        st.dataframe(
            pd.DataFrame(history_data),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "↓ Tải lịch sử tính toán",
            data=pd.DataFrame(history_data).to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="NOVA_BANK_history.csv",
            mime="text/csv"
        )

        if st.button("Xóa toàn bộ lịch sử"):

            st.session_state.history = []
            st.session_state.latest_result = None
            st.rerun()

    else:

        st.info("Bạn chưa có lịch sử tính toán.")

        if st.button("Đi đến công cụ tính lãi →"):
            st.query_params["page"] = "calculator"
            st.rerun()


# =========================================================
# 13. TRANG KIẾN THỨC TÀI CHÍNH
# =========================================================

elif route == "guide":

    render_html("""
    <div class="page-title">
        Kiến thức tài chính
    </div>

    <div class="page-subtitle">
        Những kiến thức cơ bản giúp bạn hiểu rõ hơn
        về tiền gửi tiết kiệm.
    </div>
    """)

    knowledge = [
        (
            "01. Lãi suất tiết kiệm là gì?",
            "Lãi suất tiết kiệm là tỷ lệ phần trăm tiền lãi "
            "người gửi nhận được dựa trên số tiền gửi và thời gian gửi."
        ),
        (
            "02. Tiền gửi có kỳ hạn",
            "Là hình thức gửi tiền với thời gian gửi được thỏa thuận "
            "trước giữa khách hàng và ngân hàng."
        ),
        (
            "03. Tiền gửi không kỳ hạn",
            "Là hình thức gửi tiền không xác định kỳ hạn cố định. "
            "Khách hàng có thể rút tiền linh hoạt theo điều kiện ngân hàng."
        ),
        (
            "04. Lãi đơn",
            "Lãi đơn được tính dựa trên số tiền gốc ban đầu, "
            "lãi suất và thời gian gửi."
        ),
        (
            "05. Lãi kép",
            "Lãi kép là cách tính lãi trong đó tiền lãi sau mỗi kỳ "
            "có thể được cộng vào vốn gốc để tiếp tục tính lãi "
            "ở những kỳ tiếp theo."
        )
    ]

    for title, description in knowledge:

        with st.container(border=True):

            st.markdown(f"### {title}")
            st.write(description)

    st.markdown("### Công thức tính lãi đơn")

    st.latex(
        r"I=P\times\frac{r}{100}\times\frac{n}{12}"
    )

    st.markdown("""
    - **I:** Tiền lãi.
    - **P:** Tiền gốc.
    - **r:** Lãi suất năm.
    - **n:** Số tháng gửi.
    """)

    with st.expander("Xem ví dụ minh họa"):

        st.write(
            "Gửi 100.000.000 VNĐ trong 6 tháng "
            "với lãi suất 5%/năm."
        )

        st.latex(
            r"I=100.000.000\times\frac{5}{100}\times\frac{6}{12}"
        )

        st.success(
            "Tiền lãi dự kiến: 2.500.000 VNĐ."
        )

    st.info(
        "Thông tin mang tính chất học tập và tham khảo. "
        "Điều kiện tiền gửi thực tế tùy thuộc từng ngân hàng."
    )


# =========================================================
# 14. FOOTER
# =========================================================

render_html("""
<div class="nova-footer">

    <div class="footer-logo">
        NOVA<span style="color:#C5A46D;">.</span>
    </div>

    <div style="margin-top:10px;">
        DIGITAL BANKING EXPERIENCE
    </div>

    <div style="margin-top:10px;">
        © 2026 NOVA BANK · SMART SAVINGS CALCULATOR
    </div>

    <div style="margin-top:8px;">
        SIMPLICITY · TRANSPARENCY · SMART SAVINGS
    </div>

</div>
""")
