
import os
from datetime import datetime

import pandas as pd
import streamlit as st

# Gemini AI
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
    page_title="NOVA BANK | Smart Savings",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

NAVY = "#10243A"
NAVY_LIGHT = "#1B3550"
GOLD = "#C5A46D"
CREAM = "#F5F3EE"
WHITE = "#FFFFFF"

GEMINI_MODEL = "gemini-3.5-flash-lite"


# =========================================================
# 2. CSS - GIAO DIỆN NOVA BANK
# =========================================================

st.markdown("""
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

/* GENERAL */

.stApp {
    background: var(--cream);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1250px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

#MainMenu,
footer {
    visibility: hidden;
}

/* HEADER */

.brand {
    background: var(--navy);
    padding: 24px 34px;
    border-radius: 13px 13px 0 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    min-height: 105px;
}

.brand-logo {
    color: white;
    font-size: 32px;
    font-weight: 800;
    letter-spacing: 6px;
    line-height: 1;
}

.brand-logo span {
    color: var(--gold);
}

.brand-caption {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 4px;
    margin-top: 12px;
}

.brand-right {
    color: #D7BD91;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 3px;
}

/* NAVIGATION */

div[role="radiogroup"] {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    background: white;
    padding: 12px 20px;
    border: 1px solid var(--border);
    border-radius: 0 0 13px 13px;
    margin-bottom: 35px;
}

div[role="radiogroup"] label {
    padding: 10px 16px;
    border-radius: 9px;
    transition: 0.2s;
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

/* TITLES */

.page-title {
    color: var(--navy);
    font-family: 'Playfair Display', serif;
    font-size: 34px;
    font-weight: 600;
    line-height: 1.3;
    margin-bottom: 10px;
}

.page-subtitle {
    color: var(--muted);
    font-size: 14px;
    line-height: 1.8;
    margin-bottom: 28px;
}

.section-title {
    color: var(--navy);
    font-size: 21px;
    font-weight: 700;
    margin-bottom: 18px;
}

/* HERO */

.hero {
    background:
        linear-gradient(
            90deg,
            rgba(16,36,58,0.97),
            rgba(16,36,58,0.73)
        ),
        url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1600&q=85");

    background-size: cover;
    background-position: center;
    border-radius: 14px;
    padding: 45px;
    margin-bottom: 35px;
    min-height: 270px;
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
    font-size: 42px;
    line-height: 1.2;
    margin-top: 16px;
}

.hero-text {
    color: #D9E2EC;
    font-size: 14px;
    line-height: 1.9;
    max-width: 600px;
    margin-top: 15px;
}

/* OVERVIEW CARDS */

.overview-link {
    display: flex;
    flex-direction: column;
    justify-content: space-between;

    min-height: 245px;
    height: 100%;

    padding: 25px;

    background: white;
    border: 1px solid var(--border);
    border-radius: 13px;

    text-decoration: none !important;

    transition: all 0.25s ease;
    margin-bottom: 18px;
}

.overview-link:hover {
    border-color: var(--gold);
    background: #FBFAF7;

    transform: translateY(-4px);

    box-shadow:
        0 10px 25px rgba(16,36,58,0.08);
}

.overview-link h2 {
    color: var(--navy) !important;
    font-size: 23px;
    font-weight: 700;
    margin: 0 0 15px 0;
}

.overview-link p {
    color: #526171;
    font-size: 14px;
    line-height: 1.8;
    margin-bottom: 22px;
}

.card-action {
    display: block;
    width: 100%;

    background: var(--navy);
    color: white;

    text-align: center;
    padding: 14px;

    border-radius: 9px;

    font-weight: 600;
    font-size: 14px;

    margin-top: auto;
    transition: 0.2s;
}

.overview-link:hover .card-action {
    background: var(--gold);
    color: var(--navy);
}

/* CALCULATOR */

.calculator-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 28px;
    margin-bottom: 25px;
    width: 100%;
}

.calculator-result {
    width: 100%;
    background: linear-gradient(
        120deg,
        var(--navy),
        var(--navy-light)
    );

    border-radius: 14px;
    padding: 30px;
    color: white;
    margin-top: 22px;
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
    font-size: 35px;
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
    font-size: 13px;
    margin-top: 15px;
}

/* INPUTS */

div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background: white;
    border-radius: 8px;
}

.stNumberInput label,
.stSelectbox label {
    color: var(--navy);
    font-weight: 600;
}

/* BUTTONS */

.stButton > button,
.stFormSubmitButton > button {
    background: var(--navy);
    color: white;

    border: 1px solid var(--navy);
    border-radius: 8px;

    min-height: 45px;

    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: var(--gold);
    color: var(--navy);
    border-color: var(--gold);
}

/* INFO */

.info-card {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 22px;
    height: 100%;
}

.info-title {
    color: var(--navy);
    font-weight: 700;
    font-size: 16px;
}

.info-text {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.8;
    margin-top: 10px;
}

/* FOOTER */

.footer {
    border-top: 1px solid var(--border);
    margin-top: 45px;
    padding-top: 25px;
    text-align: center;
    color: #929AA4;
    font-size: 10px;
    letter-spacing: 1.5px;
}

.footer-logo {
    font-size: 24px;
    color: var(--navy);
    font-weight: 800;
    letter-spacing: 5px;
}

/* RESPONSIVE */

@media(max-width: 700px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    .brand {
        padding: 20px;
    }

    .brand-logo {
        font-size: 25px;
    }

    .brand-right {
        display: none;
    }

    .hero {
        padding: 25px;
        min-height: 230px;
    }

    .hero-title {
        font-size: 30px;
    }

    .page-title {
        font-size: 27px;
    }

    .overview-link {
        min-height: 210px;
    }

    .calculator-card {
        padding: 18px;
    }

    .result-number {
        font-size: 27px;
    }

    div[role="radiogroup"] {
        gap: 3px;
        padding: 10px;
    }

    div[role="radiogroup"] label {
        padding: 8px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. SESSION STATE
# =========================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# =========================================================
# 4. HÀM XỬ LÝ
# =========================================================

def format_money(value):
    return f"{value:,.0f} VNĐ"


def calculate_savings(principal, annual_rate, months):
    """
    Công thức lãi đơn:
    Tiền lãi = Gốc x Lãi suất năm x Số tháng / 12
    """

    interest = (
        principal
        * (annual_rate / 100)
        * months / 12
    )

    total = principal + interest

    return interest, total


def get_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


def go_to_page(page_name):
    st.query_params["page"] = page_name
    st.rerun()


# =========================================================
# 5. HEADER
# =========================================================

st.markdown("""
<div class="brand">

    <div>
        <div class="brand-logo">
            NOVA<span>.</span>
        </div>

        <div class="brand-caption">
            DIGITAL BANKING
        </div>
    </div>

    <div class="brand-right">
        SMART SAVINGS EXPERIENCE
    </div>

</div>
""", unsafe_allow_html=True)


# =========================================================
# 6. NAVIGATION - THANH CÔNG CỤ NGANG
# =========================================================

pages = [
    "Tổng quan",
    "Tính lãi tiết kiệm",
    "NOVA AI",
    "Lịch sử",
    "Kiến thức"
]

page_map = {
    "Tổng quan": "overview",
    "Tính lãi tiết kiệm": "calculator",
    "NOVA AI": "ai",
    "Lịch sử": "history",
    "Kiến thức": "guide"
}

current_route = st.query_params.get("page", "overview")

if current_route not in page_map.values():
    current_route = "overview"

current_index = list(page_map.values()).index(current_route)

page = st.radio(
    "Điều hướng",
    pages,
    index=current_index,
    horizontal=True,
    label_visibility="collapsed",
    key="navigation"
)

route = page_map[page]

if route != current_route:
    st.query_params["page"] = route
    st.rerun()


# =========================================================
# 7. TRANG TỔNG QUAN
# =========================================================

if route == "overview":

    st.markdown("""
    <div class="hero">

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
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="page-title">
        Chào mừng đến với NOVA BANK
    </div>

    <div class="page-subtitle">
        Khám phá các tiện ích quản lý và tìm hiểu tiền gửi tiết kiệm.
    </div>
    """, unsafe_allow_html=True)

    # HÀNG 1

    col1, col2 = st.columns(2, gap="large")

    with col1:

        st.markdown("""
        <a href="?page=calculator" class="overview-link">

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
        """, unsafe_allow_html=True)

    with col2:

        st.markdown("""
        <a href="?page=ai" class="overview-link">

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
        """, unsafe_allow_html=True)

    # HÀNG 2

    col3, col4 = st.columns(2, gap="large")

    with col3:

        st.markdown("""
        <a href="?page=history" class="overview-link">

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
        """, unsafe_allow_html=True)

    with col4:

        st.markdown("""
        <a href="?page=guide" class="overview-link">

            <div>
                <h2>◇ Kiến thức tài chính</h2>

                <p>
                    Tìm hiểu về lãi suất, tiền gửi có kỳ hạn,
                    tiền gửi không kỳ hạn và công thức tính lãi.
                </p>
            </div>

            <div class="card-action">
                Khám phá kiến thức →
            </div>

        </a>
        """, unsafe_allow_html=True)

    # KẾT QUẢ GẦN NHẤT

    if st.session_state.latest_result:

        st.markdown("### Kết quả tính toán gần nhất")

        r = st.session_state.latest_result

        col_a, col_b = st.columns(2)

        with col_a:
            st.metric(
                "Tiền lãi dự kiến",
                format_money(r["interest"])
            )

        with col_b:
            st.metric(
                "Tổng tiền đến hạn",
                format_money(r["total"])
            )


# =========================================================
# 8. TRANG TÍNH LÃI TIẾT KIỆM - FULL WIDTH
# =========================================================

elif route == "calculator":

    st.markdown("""
    <div class="page-title">
        Công cụ tính lãi tiền gửi tiết kiệm
    </div>

    <div class="page-subtitle">
        Nhập thông tin khoản tiền gửi để ước tính số tiền lãi
        và tổng số tiền nhận được khi đến hạn.
    </div>
    """, unsafe_allow_html=True)

    # FORM TOÀN CHIỀU NGANG

    with st.container(border=True):

        st.markdown("### Thông tin tiền gửi")

        with st.form("calculator_form"):

            col1, col2, col3 = st.columns(
                [2, 1, 1],
                gap="large"
            )

            with col1:

                principal = st.number_input(
                    "Số tiền gửi (VNĐ)",
                    min_value=0,
                    value=50000000,
                    step=1000000,
                    format="%d"
                )

            with col2:

                rate = st.number_input(
                    "Lãi suất (%/năm)",
                    min_value=0.0,
                    value=6.0,
                    step=0.1,
                    format="%.2f"
                )

            with col3:

                months = st.selectbox(
                    "Kỳ hạn gửi",
                    [1, 2, 3, 6, 9, 12, 18, 24, 36],
                    index=5,
                    format_func=lambda x: f"{x} tháng"
                )

            st.caption(
                "Nhập số tiền gốc, lãi suất năm và kỳ hạn gửi."
            )

            submitted = st.form_submit_button(
                "TÍNH TIỀN GỬI",
                use_container_width=True
            )

        if submitted:

            if principal <= 0:

                st.error(
                    "Vui lòng nhập số tiền gửi lớn hơn 0."
                )

            else:

                interest, total = calculate_savings(
                    principal,
                    rate,
                    months
                )

                result = {
                    "principal": principal,
                    "rate": rate,
                    "months": months,
                    "interest": interest,
                    "total": total,
                    "date": datetime.now().strftime(
                        "%d/%m/%Y %H:%M"
                    )
                }

                st.session_state.latest_result = result

                st.session_state.history.insert(
                    0,
                    result
                )

                st.success(
                    "Đã tính toán thành công!"
                )

    # KẾT QUẢ FULL WIDTH

    if st.session_state.latest_result:

        r = st.session_state.latest_result

        st.markdown("### Kết quả tính toán")

        st.markdown(f"""
        <div class="calculator-result">

            <div class="result-label">
                SỐ TIỀN LÃI NHẬN ĐƯỢC
            </div>

            <div class="result-number">
                {format_money(r['interest'])}
            </div>

            <div class="result-caption">
                Tiền lãi dự kiến khi kết thúc kỳ hạn
            </div>

            <hr style="
                border-color:rgba(255,255,255,0.2);
                margin:25px 0;
            ">

            <div class="result-row">
                <span>Số tiền gốc ban đầu</span>
                <b>{format_money(r['principal'])}</b>
            </div>

            <div class="result-row">
                <span>Lãi suất áp dụng</span>
                <b>{r['rate']:.2f}%/năm</b>
            </div>

            <div class="result-row">
                <span>Kỳ hạn gửi</span>
                <b>{r['months']} tháng</b>
            </div>

            <hr style="
                border-color:rgba(255,255,255,0.2);
                margin:25px 0;
            ">

            <div class="result-label">
                TỔNG TIỀN NHẬN ĐƯỢC KHI ĐẾN HẠN
            </div>

            <div class="result-number">
                {format_money(r['total'])}
            </div>

        </div>
        """, unsafe_allow_html=True)

        export_data = pd.DataFrame([{
            "Tiền gốc": r["principal"],
            "Lãi suất (%/năm)": r["rate"],
            "Kỳ hạn (tháng)": r["months"],
            "Tiền lãi": r["interest"],
            "Tổng tiền": r["total"],
            "Thời gian": r["date"]
        }])

        st.download_button(
            "↓ Tải kết quả tính toán (CSV)",
            data=export_data.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="NOVA_BANK_result.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "Kết quả tính toán sẽ xuất hiện tại đây "
            "sau khi bạn nhập thông tin và nhấn TÍNH TIỀN GỬI."
        )

    # CÔNG THỨC

    st.markdown("---")

    st.markdown(
        '<div class="section-title">'
        'Công thức tính lãi suất tiết kiệm'
        '</div>',
        unsafe_allow_html=True
    )

    st.latex(
        r"I=P\\times\\frac{r}{100}\\times\\frac{n}{12}"
    )

    st.markdown("""
    Trong đó:

    - **I:** Số tiền lãi nhận được.
    - **P:** Số tiền gửi ban đầu.
    - **r:** Lãi suất năm (đơn vị phần trăm).
    - **n:** Kỳ hạn gửi tính theo tháng.
    """)

    with st.expander("Xem ví dụ minh họa"):

        st.write(
            "Giả sử bạn gửi 50.000.000 VNĐ trong 12 tháng "
            "với lãi suất 6%/năm."
        )

        st.latex(
            r"I=50.000.000\\times\\frac{6}{100}\\times\\frac{12}{12}"
        )

        st.success(
            "Tiền lãi dự kiến: 3.000.000 VNĐ. "
            "Tổng tiền nhận được: 53.000.000 VNĐ."
        )

    st.warning(
        "Kết quả chỉ mang tính chất tham khảo theo phương pháp "
        "lãi đơn. Tiền lãi thực tế có thể khác do cách tính ngày, "
        "làm tròn và chính sách trả lãi của từng ngân hàng."
    )


# =========================================================
# 9. TRANG NOVA AI
# =========================================================

elif route == "ai":

    st.markdown("""
    <div class="page-title">
        NOVA AI Assistant
    </div>

    <div class="page-subtitle">
        Trợ lý AI hỗ trợ giải thích kiến thức và công thức
        liên quan đến tiền gửi tiết kiệm.
    </div>
    """, unsafe_allow_html=True)

    api_key = get_api_key()

    if not GEMINI_AVAILABLE:

        st.error(
            "Chưa cài thư viện google-genai. "
            "Hãy chạy pip install -r requirements.txt."
        )

    elif not api_key:

        st.warning(
            "Bạn chưa cấu hình GEMINI_API_KEY."
        )

        st.info(
            "Hãy tạo API Key trong Google AI Studio "
            "và thêm vào file .streamlit/secrets.toml."
        )

    else:

        # HIỂN THỊ LỊCH SỬ CHAT

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        question = st.chat_input(
            "Nhập câu hỏi về tiết kiệm..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            # THÔNG TIN KẾT QUẢ TÍNH TOÁN

            r = st.session_state.latest_result

            if r:

                context = f"""
                Kết quả tính toán gần nhất:

                Tiền gốc: {format_money(r['principal'])}
                Lãi suất: {r['rate']}%/năm
                Kỳ hạn: {r['months']} tháng
                Tiền lãi: {format_money(r['interest'])}
                Tổng tiền: {format_money(r['total'])}
                """

            else:

                context = (
                    "Người dùng chưa thực hiện tính toán tiền gửi."
                )

            system_instruction = f"""
            Bạn là NOVA AI, trợ lý kiến thức tiết kiệm của NOVA BANK.

            Nhiệm vụ:
            1. Trả lời bằng tiếng Việt.
            2. Giải thích dễ hiểu, rõ ràng.
            3. Hỗ trợ giải thích lãi suất và công thức tính lãi.
            4. Không tự bịa lãi suất của ngân hàng.
            5. Không yêu cầu mật khẩu, mã OTP hoặc thông tin đăng nhập.
            6. Không đưa ra cam kết lợi nhuận.
            7. Nếu người dùng hỏi kết quả tính toán,
               hãy dựa trên dữ liệu bên dưới.

            {context}
            """

            try:

                with st.chat_message("assistant"):

                    with st.spinner(
                        "NOVA AI đang xử lý câu hỏi..."
                    ):

                        client = genai.Client(
                            api_key=api_key
                        )

                        contents = []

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

                        response = client.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=contents,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                temperature=0.6
                            )
                        )

                        answer = (
                            response.text
                            or "NOVA AI chưa tạo được câu trả lời."
                        )

                        st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(
                    "Không thể kết nối NOVA AI. "
                    "Vui lòng kiểm tra API Key, tên model "
                    "và hạn mức sử dụng."
                )

                st.caption(str(e))

        if st.button(
            "🗑 Xóa lịch sử trò chuyện",
            use_container_width=False
        ):

            st.session_state.chat_history = []
            st.rerun()


# =========================================================
# 10. TRANG LỊCH SỬ
# =========================================================

elif route == "history":

    st.markdown("""
    <div class="page-title">
        Lịch sử tính toán
    </div>

    <div class="page-subtitle">
        Theo dõi và xem lại những kết quả tính toán
        trong phiên sử dụng hiện tại.
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.history:

        history_data = []

        for r in st.session_state.history:

            history_data.append({
                "Thời gian": r["date"],
                "Tiền gốc": format_money(r["principal"]),
                "Lãi suất": f"{r['rate']:.2f}%/năm",
                "Kỳ hạn": f"{r['months']} tháng",
                "Tiền lãi": format_money(r["interest"]),
                "Tổng tiền": format_money(r["total"])
            })

        st.dataframe(
            pd.DataFrame(history_data),
            use_container_width=True,
            hide_index=True
        )

        history_csv = pd.DataFrame(history_data)

        st.download_button(
            "↓ Tải lịch sử tính toán",
            data=history_csv.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="NOVA_BANK_history.csv",
            mime="text/csv"
        )

        if st.button(
            "Xóa toàn bộ lịch sử",
            use_container_width=False
        ):

            st.session_state.history = []
            st.session_state.latest_result = None
            st.rerun()

    else:

        st.info(
            "Bạn chưa thực hiện phép tính nào. "
            "Hãy sử dụng công cụ tính lãi để tạo lịch sử."
        )

        if st.button("Đi đến công cụ tính lãi →"):

            go_to_page("calculator")


# =========================================================
# 11. TRANG KIẾN THỨC TÀI CHÍNH
# =========================================================

elif route == "guide":

    st.markdown("""
    <div class="page-title">
        Kiến thức tài chính
    </div>

    <div class="page-subtitle">
        Tìm hiểu những khái niệm cơ bản về tiền gửi tiết kiệm
        và cách tính tiền lãi.
    </div>
    """, unsafe_allow_html=True)

    with st.container(border=True):

        st.markdown("### 01. Lãi suất tiết kiệm là gì?")

        st.write(
            "Lãi suất tiết kiệm là tỷ lệ phần trăm tiền lãi "
            "mà người gửi nhận được dựa trên số tiền gửi "
            "và thời gian gửi tại ngân hàng."
        )

    with st.container(border=True):

        st.markdown("### 02. Tiền gửi có kỳ hạn")

        st.write(
            "Là hình thức gửi tiền với thời gian gửi được "
            "thỏa thuận trước giữa khách hàng và ngân hàng. "
            "Kỳ hạn có thể là 1 tháng, 3 tháng, 6 tháng, "
            "12 tháng hoặc các kỳ hạn khác."
        )

    with st.container(border=True):

        st.markdown("### 03. Tiền gửi không kỳ hạn")

        st.write(
            "Là hình thức gửi tiền không xác định kỳ hạn cố định. "
            "Khách hàng có thể rút tiền linh hoạt theo điều kiện "
            "của ngân hàng. Lãi suất thường khác với tiền gửi "
            "có kỳ hạn."
        )

    with st.container(border=True):

        st.markdown("### 04. Công thức tính lãi đơn")

        st.latex(
            r"I=P\\times\\frac{r}{100}\\times\\frac{n}{12}"
        )

        st.write("""
        - I: Tiền lãi.
        - P: Tiền gốc.
        - r: Lãi suất năm.
        - n: Số tháng gửi.
        """)

    with st.container(border=True):

        st.markdown("### 05. Ví dụ thực tế")

        st.write(
            "Giả sử bạn gửi 100 triệu đồng trong 6 tháng "
            "với lãi suất 5%/năm."
        )

        st.latex(
            r"I=100.000.000\\times\\frac{5}{100}\\times\\frac{6}{12}"
        )

        st.success(
            "Tiền lãi dự kiến: 2.500.000 VNĐ."
        )

    st.info(
        "Nội dung mang tính chất học tập và tham khảo. "
        "Điều kiện tiền gửi thực tế tùy thuộc từng ngân hàng."
    )


# =========================================================
# 12. FOOTER
# =========================================================

st.markdown("""
<div class="footer">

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
""", unsafe_allow_html=True)
