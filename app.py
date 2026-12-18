
import os
import textwrap
from datetime import datetime

import pandas as pd
import streamlit as st

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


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
GOLD = "#C5A46D"
CREAM = "#F5F3EE"

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)


# =========================================================
# 2. HTML RENDER HELPER
# =========================================================

def render_html(content):
    """
    Loại bỏ khoảng trắng đầu dòng trong HTML.
    Tránh Streamlit hiểu HTML là code block.
    """
    st.markdown(
        textwrap.dedent(content).strip(),
        unsafe_allow_html=True
    )


# =========================================================
# 3. CSS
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

.brand {
    background: var(--navy);
    padding: 24px 35px;
    border-radius: 13px 13px 0 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    min-height: 110px;
    width: 100%;
    box-sizing: border-box;
}

.brand-logo {
    color: white;
    font-size: 34px;
    font-weight: 800;
    letter-spacing: 7px;
}

.brand-logo span {
    color: var(--gold);
}

.brand-caption {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 4px;
    margin-top: 8px;
}

.brand-right {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 600;
}

/* NAVIGATION */

div[role="radiogroup"] {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    background: white;
    padding: 14px 20px;
    border: 1px solid var(--border);
    border-radius: 0 0 13px 13px;
    margin-bottom: 35px;
}

div[role="radiogroup"] label {
    padding: 10px 16px;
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

/* TITLES */

.page-title {
    color: var(--navy);
    font-family: 'Playfair Display', serif;
    font-size: 36px;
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

.hero {
    background:
        linear-gradient(
            90deg,
            rgba(16,36,58,0.96),
            rgba(16,36,58,0.65)
        ),
        url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1800&q=85");

    background-size: cover;
    background-position: center;
    border-radius: 14px;
    padding: 50px;
    margin-bottom: 38px;
    min-height: 280px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    box-sizing: border-box;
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
    font-size: 46px;
    line-height: 1.2;
    margin-top: 15px;
}

.hero-text {
    color: #E0E6ED;
    font-size: 15px;
    line-height: 1.9;
    max-width: 650px;
    margin-top: 15px;
}

/* OVERVIEW CARDS */

.overview-link {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-sizing: border-box;

    min-height: 245px;
    height: 100%;
    padding: 27px;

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
    box-shadow: 0 10px 25px rgba(16,36,58,0.08);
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
    box-sizing: border-box;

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
    width: 100%;
    box-sizing: border-box;
    background: white;
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 30px;
    margin-bottom: 25px;
}

.calculator-result {
    width: 100%;
    box-sizing: border-box;
    background: linear-gradient(120deg, var(--navy), var(--navy-light));
    border-radius: 14px;
    padding: 32px;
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
    font-size: 25px;
    color: var(--navy);
    font-weight: 800;
    letter-spacing: 6px;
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

    .brand {
        padding: 20px;
        min-height: 90px;
    }

    .brand-logo {
        font-size: 27px;
    }

    .brand-right {
        display: none;
    }

    .hero {
        padding: 25px;
        min-height: 240px;
    }

    .hero-title {
        font-size: 32px;
    }

    .page-title {
        font-size: 28px;
    }

    .overview-link {
        min-height: 215px;
        padding: 20px;
    }

    .calculator-card {
        padding: 18px;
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
    "chat_history": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# 5. FUNCTIONS
# =========================================================

def format_money(value):
    return f"{value:,.0f} VNĐ"


def calculate_savings(principal, rate, months):
    interest = principal * (rate / 100) * months / 12
    total = principal + interest
    return interest, total


def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
        if key:
            return key
    except Exception:
        pass

    return os.getenv("GEMINI_API_KEY", "")


def go_to_page(page_name):
    st.query_params["page"] = page_name
    st.rerun()


def save_result(principal, rate, months):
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
        "date": datetime.now().strftime("%d/%m/%Y %H:%M")
    }

    st.session_state.latest_result = result
    st.session_state.history.insert(0, result)


# =========================================================
# 6. HEADER
# =========================================================

render_html("""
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
""")


# =========================================================
# 7. NAVIGATION
# =========================================================

pages = {
    "Tổng quan": "overview",
    "Tính lãi tiết kiệm": "calculator",
    "NOVA AI": "ai",
    "Lịch sử": "history",
    "Kiến thức": "guide"
}

current_route = st.query_params.get("page", "overview")

if current_route not in pages.values():
    current_route = "overview"

current_label = next(
    label for label, value in pages.items()
    if value == current_route
)

selected_page = st.radio(
    "Điều hướng",
    list(pages.keys()),
    index=list(pages.keys()).index(current_label),
    horizontal=True,
    label_visibility="collapsed",
    key="main_navigation"
)

route = pages[selected_page]

if route != current_route:
    st.query_params["page"] = route
    st.rerun()


# =========================================================
# 8. OVERVIEW
# =========================================================

if route == "overview":

    render_html("""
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

    <div class="page-title">
        Chào mừng đến với NOVA BANK
    </div>

    <div class="page-subtitle">
        Khám phá các tiện ích quản lý và tìm hiểu tiền gửi tiết kiệm.
    </div>
    """)

    # CARD ROW 1

    col1, col2 = st.columns(2, gap="large")

    with col1:
        render_html("""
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
        """)

    with col2:
        render_html("""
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
        """)

    # CARD ROW 2

    col3, col4 = st.columns(2, gap="large")

    with col3:
        render_html("""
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
        """)

    with col4:
        render_html("""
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
        """)

    if st.session_state.latest_result:

        st.markdown("### Kết quả tính toán gần nhất")

        result = st.session_state.latest_result

        c1, c2 = st.columns(2)

        c1.metric(
            "Tiền lãi dự kiến",
            format_money(result["interest"])
        )

        c2.metric(
            "Tổng tiền đến hạn",
            format_money(result["total"])
        )


# =========================================================
# 9. SAVINGS CALCULATOR
# =========================================================

elif route == "calculator":

    render_html("""
    <div class="page-title">
        Công cụ tính lãi tiền gửi tiết kiệm
    </div>

    <div class="page-subtitle">
        Nhập thông tin khoản tiền gửi để ước tính số tiền lãi
        và tổng số tiền nhận được khi đến hạn.
    </div>
    """)

    render_html("""
    <div class="section-title">
        Thông tin tiền gửi
    </div>
    """)

    # FULL WIDTH FORM

    with st.container(border=True):

        with st.form("calculator_form"):

            c1, c2, c3 = st.columns(
                [2, 1, 1],
                gap="large"
            )

            with c1:
                principal = st.number_input(
                    "Số tiền gửi (VNĐ)",
                    min_value=0,
                    value=50000000,
                    step=1000000,
                    format="%d"
                )

            with c2:
                rate = st.number_input(
                    "Lãi suất (%/năm)",
                    min_value=0.0,
                    value=6.0,
                    step=0.1,
                    format="%.2f"
                )

            with c3:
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
                st.error("Vui lòng nhập số tiền lớn hơn 0.")

            else:
                save_result(principal, rate, months)
                st.success("Tính toán thành công!")

    # RESULT

    result = st.session_state.latest_result

    if result:

        render_html("""
        <div class="section-title">
            Kết quả tính toán
        </div>
        """)

        render_html(f"""
        <div class="calculator-result">

            <div class="result-label">
                SỐ TIỀN LÃI NHẬN ĐƯỢC
            </div>

            <div class="result-number">
                {format_money(result["interest"])}
            </div>

            <div class="result-caption">
                Tiền lãi dự kiến khi kết thúc kỳ hạn
            </div>

            <hr style="border-color:rgba(255,255,255,0.2);margin:25px 0;">

            <div class="result-row">
                <span>Số tiền gốc ban đầu</span>
                <b>{format_money(result["principal"])}</b>
            </div>

            <div class="result-row">
                <span>Lãi suất áp dụng</span>
                <b>{result["rate"]:.2f}%/năm</b>
            </div>

            <div class="result-row">
                <span>Kỳ hạn gửi</span>
                <b>{result["months"]} tháng</b>
            </div>

            <div class="result-row">
                <span>Ngày tính toán</span>
                <b>{result["date"]}</b>
            </div>

            <hr style="border-color:rgba(255,255,255,0.2);margin:25px 0;">

            <div class="result-label">
                TỔNG TIỀN NHẬN ĐƯỢC KHI ĐẾN HẠN
            </div>

            <div class="result-number">
                {format_money(result["total"])}
            </div>

        </div>
        """)

        export_data = pd.DataFrame([{
            "Tien goc": result["principal"],
            "Lai suat": result["rate"],
            "Ky han": result["months"],
            "Tien lai": result["interest"],
            "Tong tien": result["total"],
            "Thoi gian": result["date"]
        }])

        st.download_button(
            "↓ Tải kết quả tính toán",
            data=export_data.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="NOVA_BANK_result.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Kết quả sẽ hiển thị tại đây sau khi bạn thực hiện tính toán."
        )

    st.divider()

    st.markdown("### Công thức tính lãi")

    st.latex(
        r"I=P\times\frac{r}{100}\times\frac{n}{12}"
    )

    st.markdown("""
    - **I:** Số tiền lãi.
    - **P:** Số tiền gửi ban đầu.
    - **r:** Lãi suất năm (%).
    - **n:** Kỳ hạn gửi (tháng).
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
            "Tiền lãi: 3.000.000 VNĐ. "
            "Tổng tiền: 53.000.000 VNĐ."
        )

    st.warning(
        "Kết quả mang tính chất tham khảo theo phương pháp lãi đơn. "
        "Số tiền thực tế có thể khác tùy chính sách của ngân hàng."
    )


# =========================================================
# 10. NOVA AI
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
            "Bạn chưa cấu hình GEMINI_API_KEY trong secrets.toml."
        )

    else:

        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input(
            "Nhập câu hỏi của bạn..."
        )

        if question:

            st.session_state.chat_history.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            result = st.session_state.latest_result

            if result:
                context = f"""
                Kết quả tính toán gần nhất:
                Tiền gốc: {format_money(result["principal"])}
                Lãi suất: {result["rate"]}%/năm
                Kỳ hạn: {result["months"]} tháng
                Tiền lãi: {format_money(result["interest"])}
                Tổng tiền: {format_money(result["total"])}
                """
            else:
                context = "Chưa có kết quả tính toán."

            system_instruction = f"""
            Bạn là NOVA AI, trợ lý kiến thức tiết kiệm của NOVA BANK.

            Hãy:
            - Trả lời bằng tiếng Việt.
            - Giải thích dễ hiểu, lịch sự và rõ ràng.
            - Hỗ trợ kiến thức lãi suất và công thức tính lãi.
            - Không tự bịa lãi suất ngân hàng.
            - Không yêu cầu mật khẩu hoặc mã OTP.
            - Không cam kết lợi nhuận.

            Dữ liệu người dùng:
            {context}
            """

            try:

                with st.chat_message("assistant"):

                    with st.spinner("NOVA AI đang suy nghĩ..."):

                        client = genai.Client(api_key=api_key)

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

            except Exception as error:

                st.error(
                    "Không thể kết nối NOVA AI. "
                    "Vui lòng kiểm tra API Key và tên model."
                )

                st.caption(str(error))

    if st.button("🗑 Xóa lịch sử trò chuyện"):

        st.session_state.chat_history = []
        st.rerun()


# =========================================================
# 11. HISTORY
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
                "Tiền gốc": format_money(item["principal"]),
                "Lãi suất": f'{item["rate"]:.2f}%/năm',
                "Kỳ hạn": f'{item["months"]} tháng',
                "Tiền lãi": format_money(item["interest"]),
                "Tổng tiền": format_money(item["total"])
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

        st.info(
            "Bạn chưa có lịch sử tính toán."
        )

        if st.button("Đi đến công cụ tính lãi →"):
            go_to_page("calculator")


# =========================================================
# 12. FINANCIAL KNOWLEDGE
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
        )
    ]

    for title, description in knowledge:

        with st.container(border=True):

            st.markdown(f"### {title}")
            st.write(description)

    st.markdown("### 05. Công thức tính lãi")

    st.latex(
        r"I=P\times\frac{r}{100}\times\frac{n}{12}"
    )

    st.markdown("""
    - **I:** Tiền lãi.
    - **P:** Tiền gốc.
    - **r:** Lãi suất năm.
    - **n:** Số tháng gửi.
    """)

    with st.expander("Xem ví dụ thực tế"):

        st.write(
            "Gửi 100.000.000 VNĐ trong 6 tháng "
            "với lãi suất 5%/năm."
        )

        st.latex(
            r"I=100.000.000\times\frac{5}{100}\times\frac{6}{12}"
        )

        st.success("Tiền lãi dự kiến: 2.500.000 VNĐ.")

    st.info(
        "Thông tin mang tính chất học tập và tham khảo. "
        "Điều kiện tiền gửi thực tế tùy thuộc từng ngân hàng."
    )


# =========================================================
# 13. FOOTER
# =========================================================

render_html("""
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
""")
