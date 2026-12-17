
import os
from datetime import datetime

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="NOVA BANK | Digital Savings",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.5-flash-lite"
)

# Luxury Minimalist color palette
NAVY = "#10243A"
NAVY_LIGHT = "#1B3550"
GOLD = "#C5A46D"
IVORY = "#F5F3EE"
WHITE = "#FFFFFF"
TEXT = "#243447"
MUTED = "#7B8794"
GREEN = "#16856B"


# =====================================================
# 2. CUSTOM CSS
# =====================================================

st.markdown("""
<style>

/* Import fonts */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --navy: #10243A;
    --gold: #C5A46D;
    --ivory: #F5F3EE;
    --text: #243447;
}

/* Main app */
.stApp {
    background: #F5F3EE;
    color: #243447;
    font-family: 'DM Sans', sans-serif;
}

/* Content width */
.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #10243A;
    border-right: 1px solid rgba(197,164,109,0.3);
}

section[data-testid="stSidebar"] * {
    color: #F5F3EE;
}

section[data-testid="stSidebar"] .stRadio label {
    color: #E5EAF0;
}

/* Typography */
h1, h2, h3 {
    color: #10243A !important;
    font-family: 'DM Sans', sans-serif;
    font-weight: 700;
}

p, label {
    color: #445466;
}

/* Hero */
.hero {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    padding: 48px 46px;
    min-height: 270px;
    color: white;
    background:
        linear-gradient(90deg,
            rgba(10, 28, 47, 0.97) 0%,
            rgba(16, 36, 58, 0.86) 52%,
            rgba(16, 36, 58, 0.30) 100%),
        url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1800&q=85");
    background-size: cover;
    background-position: center;
    box-shadow: 0 12px 32px rgba(16,36,58,0.12);
}

.hero-label {
    color: #D7BD91;
    font-size: 12px;
    letter-spacing: 3px;
    font-weight: 700;
    text-transform: uppercase;
}

.hero-title {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 43px;
    line-height: 1.2;
    margin-top: 16px;
    margin-bottom: 12px;
}

.hero-description {
    color: #E0E7EF;
    font-size: 15px;
    max-width: 540px;
    line-height: 1.8;
}

.hero-bottom {
    margin-top: 25px;
    color: #D7BD91;
    font-size: 12px;
    letter-spacing: 1.5px;
}

/* Section heading */
.section-heading {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    color: #10243A;
    font-weight: 600;
    margin-bottom: 5px;
}

.section-subtitle {
    font-size: 13px;
    color: #7B8794;
    margin-bottom: 22px;
}

/* Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 16px;
}

/* Metrics */
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E8E4DC;
    padding: 20px;
    border-radius: 15px;
}

div[data-testid="stMetricLabel"] {
    color: #788493;
    font-size: 12px;
    font-weight: 600;
}

div[data-testid="stMetricValue"] {
    color: #10243A;
    font-size: 25px;
    font-weight: 700;
}

/* Inputs */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    border-radius: 9px;
    border-color: #D8DDE3;
    background: #FFFFFF;
}

div[data-baseweb="input"] input {
    color: #243447;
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
    transition: all 0.2s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #C5A46D;
    border-color: #C5A46D;
    color: #10243A;
}

/* Gold result card */
.result-card {
    background: linear-gradient(135deg, #10243A, #1B3550);
    padding: 28px;
    border-radius: 17px;
    color: white;
    margin: 12px 0 20px 0;
    border: 1px solid rgba(197,164,109,0.5);
}

.result-label {
    color: #D7BD91;
    font-size: 12px;
    letter-spacing: 1.5px;
    text-transform: uppercase;
}

.result-value {
    font-family: 'Playfair Display', serif;
    color: white;
    font-size: 35px;
    font-weight: 600;
    margin: 10px 0;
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

/* Divider */
hr {
    border-color: #E4DED2;
    margin-top: 30px;
    margin-bottom: 30px;
}

/* Footer */
.footer {
    text-align: center;
    color: #929AA4;
    font-size: 11px;
    letter-spacing: 1.2px;
    padding: 25px 0 10px 0;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. HELPER FUNCTIONS
# =====================================================

def money(value):
    return f"{value:,.0f} VNĐ"


def convert_interest_rate(rate, unit):
    if unit == "%/năm":
        return rate
    elif unit == "%/tháng":
        return rate * 12
    elif unit == "%/ngày":
        return rate * 365
    return rate


def calculate_interest(principal, annual_rate, months):
    years = months / 12
    return principal * (annual_rate / 100) * years


def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        key = ""

    return key or os.getenv("GEMINI_API_KEY", "")


# =====================================================
# 4. SESSION STATE
# =====================================================

if "calculation" not in st.session_state:
    st.session_state.calculation = None

if "history" not in st.session_state:
    st.session_state.history = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# =====================================================
# 5. SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 15px 5px 28px 5px;">
        <div style="font-size: 27px; font-weight: 700;
                    letter-spacing: 3px; color: #FFFFFF;">
            NOVA<span style="color:#C5A46D;">.</span>
        </div>
        <div style="font-size: 10px; letter-spacing: 3px;
                    color: #D7BD91; margin-top: 4px;">
            DIGITAL BANKING
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Tổng quan",
            "Tiền gửi tiết kiệm",
            "Trợ lý NOVA AI",
            "Lịch sử tính toán"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    st.markdown("""
    <div style="padding: 12px 5px;">
        <div style="font-size: 10px; color: #C5A46D;
                    letter-spacing: 2px;">NOVA BANKING</div>
        <div style="font-size: 12px; color: #D9E2EC;
                    margin-top: 8px; line-height: 1.8;">
            A refined way to manage<br>
            your financial future.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.caption("Version 1.0.0 | NOVA BANK")


# =====================================================
# 6. HERO BANNER
# =====================================================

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


# =====================================================
# 7. OVERVIEW PAGE
# =====================================================

if page == "Tổng quan":

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Your Financial Overview</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">Tổng quan thông tin tiết kiệm của bạn.</div>',
        unsafe_allow_html=True
    )

    if st.session_state.calculation:

        r = st.session_state.calculation

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "VỐN BAN ĐẦU",
            money(r["principal"])
        )

        c2.metric(
            "LÃI DỰ KIẾN",
            money(r["term_interest"])
        )

        c3.metric(
            "TỔNG TIỀN CUỐI KỲ",
            money(r["term_total"])
        )

        st.markdown("""
        <div style="background:#FFFFFF; padding:20px;
                    border-radius:15px; border:1px solid #E8E4DC;">
            <div style="color:#7B8794; font-size:11px;
                        letter-spacing:1.5px;">
                CURRENT SAVINGS PLAN
            </div>
            <div style="color:#10243A; font-size:18px;
                        font-weight:700; margin-top:8px;">
                Kế hoạch tiền gửi đang được xem gần nhất
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        st.info(
            f"Kỳ hạn: {r['term_months']} tháng · "
            f"Lãi suất: {r['term_rate']:.2f} {r['term_unit']}"
        )

    else:

        st.info(
            "Bạn chưa có kết quả tính toán. "
            "Hãy truy cập mục Tiền gửi tiết kiệm để bắt đầu."
        )

    st.markdown("<br>", unsafe_allow_html=True)

    a, b = st.columns(2)

    with a:
        st.image(
            "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=900&q=80",
            use_container_width=True
        )
        st.markdown("**NOVA Digital Banking**")
        st.caption("Công nghệ hiện đại cho trải nghiệm tài chính tinh gọn.")

    with b:
        st.image(
            "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?auto=format&fit=crop&w=900&q=80",
            use_container_width=True
        )
        st.markdown("**Your Future, Your Choice**")
        st.caption("Lập kế hoạch tiết kiệm và theo dõi dòng tiền chủ động.")


# =====================================================
# 8. SAVINGS CALCULATOR
# =====================================================

elif page == "Tiền gửi tiết kiệm":

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Savings Calculator</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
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
                    "created_at": datetime.now().strftime("%d/%m/%Y %H:%M")
                }

                st.session_state.calculation = result
                st.session_state.history.insert(0, result)
                st.success("Đã tính toán khoản tiết kiệm thành công!")

    with right:

        st.markdown("### 02. Kết quả ước tính")

        if st.session_state.calculation:

            r = st.session_state.calculation

            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">ESTIMATED MATURITY VALUE</div>
                <div class="result-value">{money(r['term_total'])}</div>
                <div class="result-note">
                    Tổng số tiền dự kiến khi kết thúc kỳ hạn
                </div>
                <hr style="border-color:rgba(255,255,255,0.2)">
                <div style="display:flex; justify-content:space-between;
                            color:white; font-size:13px; margin-top:15px;">
                    <span>Tiền gốc</span>
                    <b>{money(r['principal'])}</b>
                </div>
                <div style="display:flex; justify-content:space-between;
                            color:white; font-size:13px; margin-top:12px;">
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

            st.markdown("""
            <div style="background:white; border:1px dashed #C5A46D;
                        border-radius:16px; padding:40px 20px;
                        text-align:center;">
                <div style="font-size:42px;">✦</div>
                <div style="font-size:17px; color:#10243A;
                            font-weight:700; margin-top:12px;">
                    Your Savings Preview
                </div>
                <div style="font-size:12px; color:#7B8794;
                            margin-top:8px;">
                    Nhập thông tin để xem kết quả khoản tiết kiệm.
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Comparison chart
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

        st.caption(
            "Biểu đồ thể hiện tiền gốc và tiền lãi ước tính "
            "theo hai hình thức gửi."
        )

        st.warning(
            "Kết quả sử dụng phương pháp tính lãi đơn và quy đổi "
            "theo năm. Đây là công cụ tham khảo, không phải cam kết "
            "chi trả của ngân hàng. Chính sách rút trước hạn và "
            "cách tính lãi thực tế có thể khác."
        )


# =====================================================
# 9. NOVA AI ASSISTANT
# =====================================================

elif page == "Trợ lý NOVA AI":

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">NOVA AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Trợ lý thông minh hỗ trợ giải thích kiến thức tiết kiệm.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="background:#10243A; padding:22px;
                border-radius:15px; color:white; margin-bottom:20px;">
        <div style="color:#D7BD91; font-size:11px;
                    letter-spacing:2px;">NOVA INTELLIGENCE</div>
        <div style="font-family:'Playfair Display',serif;
                    font-size:25px; color:white; margin-top:8px;">
            A smarter way to save.
        </div>
        <div style="color:#D9E2EC; font-size:13px; margin-top:8px;">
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
                Thông tin tính toán gần nhất:
                - Tiền gốc: {money(r['principal'])}
                - Kỳ hạn: {r['term_months']} tháng
                - Lãi có kỳ hạn: {money(r['term_interest'])}
                - Tổng tiền có kỳ hạn: {money(r['term_total'])}
                - Lãi không kỳ hạn tham khảo: {money(r['non_term_interest'])}
                """

            else:

                context = "Người dùng chưa thực hiện phép tính."

            system_instruction = f"""
            Bạn là NOVA AI, trợ lý kiến thức tài chính của NOVA BANK.

            Nhiệm vụ:
            - Trả lời bằng tiếng Việt.
            - Giải thích dễ hiểu, có cấu trúc.
            - Hỗ trợ kiến thức về tiền gửi và lãi suất.
            - Không tự bịa lãi suất hay chính sách ngân hàng.
            - Không yêu cầu người dùng cung cấp mật khẩu,
              OTP hoặc thông tin tài khoản.
            - Phân biệt rõ thông tin tham khảo và chính sách thực tế.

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
                            "Xin lỗi, NOVA AI chưa thể tạo câu trả lời."
                        )

                        st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(
                    "Không thể kết nối NOVA AI. "
                    "Hãy kiểm tra API Key, tên model hoặc hạn mức API."
                )

                st.caption(str(e))

        if st.button("Xóa lịch sử trò chuyện"):

            st.session_state.chat_history = []
            st.rerun()


# =====================================================
# 10. CALCULATION HISTORY
# =====================================================

elif page == "Lịch sử tính toán":

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Savings History</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-subtitle">'
        'Theo dõi các lần tính toán trong phiên làm việc hiện tại.'
        '</div>',
        unsafe_allow_html=True
    )

    if st.session_state.history:

        history_rows = []

        for item in st.session_state.history:

            history_rows.append({
                "Thời gian": item["created_at"],
                "Tiền gốc": money(item["principal"]),
                "Kỳ hạn": f"{item['term_months']} tháng",
                "Tiền lãi": money(item["term_interest"]),
                "Tổng tiền": money(item["term_total"])
            })

        st.dataframe(
            pd.DataFrame(history_rows),
            use_container_width=True,
            hide_index=True
        )

        if st.button("Xóa lịch sử tính toán"):

            st.session_state.history = []
            st.session_state.calculation = None
            st.rerun()

    else:

        st.info("Chưa có dữ liệu lịch sử. Hãy thực hiện phép tính đầu tiên.")


# =====================================================
# 11. FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div class="footer">
    <div style="font-size:18px; color:#10243A;
                font-weight:700; letter-spacing:3px;">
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
