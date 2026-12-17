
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


# =====================================================
# 1. PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="NOVA BANK | Savings Calculator",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

NAVY = "#10243A"
GOLD = "#C5A46D"
BG = "#F5F3EE"

GEMINI_MODEL = "gemini-3.5-flash-lite"


# =====================================================
# 2. CSS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #F5F3EE;
    color: #243447;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1120px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

#MainMenu, footer {
    visibility: hidden;
}

/* BRAND */
.brand {
    background: #10243A;
    padding: 20px 28px;
    border-radius: 14px 14px 0 0;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.brand-logo {
    color: white;
    font-size: 27px;
    font-weight: 800;
    letter-spacing: 4px;
}

.brand-logo span {
    color: #C5A46D;
}

.brand-caption {
    color: #D7BD91;
    font-size: 9px;
    letter-spacing: 3px;
}

.brand-right {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 2px;
}

/* NAVIGATION */
div[role="radiogroup"] {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    background: white;
    padding: 12px 18px;
    border: 1px solid #E8E4DC;
    border-radius: 0 0 12px 12px;
    margin-bottom: 28px;
}

div[role="radiogroup"] label {
    padding: 8px 14px;
    border-radius: 8px;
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

/* PAGE TITLES */
.page-title {
    color: #10243A;
    font-family: 'Playfair Display', serif;
    font-size: 32px;
    font-weight: 600;
    margin-bottom: 8px;
}

.page-subtitle {
    color: #7B8794;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 25px;
}

/* HERO */
.hero {
    background:
        linear-gradient(90deg,
        rgba(16,36,58,0.97),
        rgba(16,36,58,0.78)),
        url("https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?auto=format&fit=crop&w=1500&q=80");
    background-size: cover;
    background-position: center;
    border-radius: 15px;
    padding: 35px;
    margin-bottom: 28px;
}

.hero-label {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 3px;
}

.hero-title {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 34px;
    margin-top: 12px;
}

.hero-text {
    color: #D9E2EC;
    font-size: 13px;
    margin-top: 8px;
    line-height: 1.8;
}

/* CALCULATOR */
.calculator-card {
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 15px;
    padding: 24px;
}

.card-heading {
    color: #10243A;
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 18px;
}

.result-card {
    background: linear-gradient(135deg,#10243A,#1B3550);
    border-radius: 15px;
    padding: 26px;
    color: white;
    margin-top: 20px;
}

.result-label {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 2px;
}

.result-number {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 31px;
    font-weight: 600;
    margin: 12px 0;
}

.result-caption {
    color: #D9E2EC;
    font-size: 12px;
}

.result-row {
    display: flex;
    justify-content: space-between;
    color: white;
    font-size: 13px;
    margin-top: 13px;
}

/* BUTTON */
.stButton > button,
.stFormSubmitButton > button {
    background: #10243A;
    color: white;
    border: 1px solid #10243A;
    border-radius: 8px;
    min-height: 44px;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #C5A46D;
    border-color: #C5A46D;
    color: #10243A;
}

/* INPUTS */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background: white;
    border-radius: 8px;
}

/* INFO CARDS */
.info-card {
    background: white;
    border: 1px solid #E8E4DC;
    border-radius: 12px;
    padding: 20px;
    height: 100%;
}

.info-title {
    color: #10243A;
    font-weight: 700;
    font-size: 15px;
}

.info-text {
    color: #7B8794;
    font-size: 12px;
    line-height: 1.8;
    margin-top: 8px;
}

/* FOOTER */
.footer {
    border-top: 1px solid #E3DED4;
    margin-top: 40px;
    padding-top: 25px;
    text-align: center;
    color: #929AA4;
    font-size: 10px;
    letter-spacing: 1.5px;
}

h1, h2, h3 {
    color: #10243A !important;
}

@media(max-width: 700px) {
    .hero {
        padding: 24px;
    }
    .hero-title {
        font-size: 27px;
    }
    .brand-right {
        display: none;
    }
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# 3. SESSION STATE
# =====================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def format_money(value):
    return f"{value:,.0f} VNĐ"


def calculate_savings(principal, rate, months):
    """
    Lãi đơn:
    Tiền lãi = Tiền gốc x Lãi suất năm / 12 x Số tháng
    """

    interest = principal * (rate / 100) / 12 * months
    total = principal + interest

    return interest, total


def get_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


# =====================================================
# 5. HEADER AND NAVIGATION
# =====================================================

st.markdown("""
<div class="brand">
    <div>
        <div class="brand-logo">NOVA<span>.</span></div>
        <div class="brand-caption">DIGITAL BANKING</div>
    </div>
    <div class="brand-right">
        SMART SAVINGS EXPERIENCE
    </div>
</div>
""", unsafe_allow_html=True)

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
    "Menu",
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


# =====================================================
# 6. OVERVIEW
# =====================================================

if route == "overview":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">WELCOME TO NOVA BANK</div>
        <div class="hero-title">
            Save Smarter.<br>Live Better.
        </div>
        <div class="hero-text">
            Công cụ hỗ trợ tính toán lãi suất tiền gửi tiết kiệm,
            giúp bạn dễ dàng ước tính khoản tiền nhận được khi đến hạn.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="page-title">Chào mừng đến với NOVA BANK</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Khám phá các tiện ích quản lý và tìm hiểu tiền gửi tiết kiệm.'
        '</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            st.markdown("### ◈ Tính lãi tiết kiệm")
            st.write(
                "Nhập số tiền gửi, lãi suất và kỳ hạn để "
                "ước tính tiền lãi và tổng tiền nhận được."
            )
            if st.button(
                "Mở công cụ tính lãi →",
                key="open_calculator",
                use_container_width=True
            ):
                st.query_params["page"] = "calculator"
                st.rerun()

    with c2:
        with st.container(border=True):
            st.markdown("### ◈ NOVA AI Assistant")
            st.write(
                "Trò chuyện với trợ lý AI để tìm hiểu "
                "công thức và kiến thức tiết kiệm."
            )
            if st.button(
                "Trò chuyện với NOVA AI →",
                key="open_ai",
                use_container_width=True
            ):
                st.query_params["page"] = "ai"
                st.rerun()

    c3, c4 = st.columns(2)

    with c3:
        with st.container(border=True):
            st.markdown("### ◈ Lịch sử tính toán")
            st.write(
                "Xem lại các kết quả tính toán trong "
                "phiên làm việc hiện tại."
            )
            if st.button(
                "Xem lịch sử →",
                key="open_history",
                use_container_width=True
            ):
                st.query_params["page"] = "history"
                st.rerun()

    with c4:
        with st.container(border=True):
            st.markdown("### ◈ Kiến thức tài chính")
            st.write(
                "Tìm hiểu lãi suất, tiền gửi có kỳ hạn "
                "và công thức tính tiền lãi."
            )
            if st.button(
                "Khám phá kiến thức →",
                key="open_guide",
                use_container_width=True
            ):
                st.query_params["page"] = "guide"
                st.rerun()

    if st.session_state.latest_result:

        st.markdown("### Kết quả tính toán gần nhất")

        r = st.session_state.latest_result

        a, b = st.columns(2)

        a.metric(
            "Tiền lãi dự kiến",
            format_money(r["interest"])
        )

        b.metric(
            "Tổng tiền đến hạn",
            format_money(r["total"])
        )


# =====================================================
# 7. SAVINGS CALCULATOR
# =====================================================

elif route == "calculator":

    st.markdown(
        '<div class="page-title">Công cụ tính lãi tiền gửi tiết kiệm</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Nhập thông tin khoản tiền gửi để ước tính số tiền lãi '
        'và tổng số tiền nhận được khi đến hạn.'
        '</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1, 1], gap="large")

    with left:

        with st.container(border=True):

            st.markdown("### Thông tin tiền gửi")

            with st.form("calculator_form"):

                principal = st.number_input(
                    "Số tiền gửi (VNĐ) *",
                    min_value=0,
                    value=50000000,
                    step=1000000,
                    format="%d"
                )

                rate = st.number_input(
                    "Lãi suất gửi (%/năm) *",
                    min_value=0.0,
                    value=6.0,
                    step=0.1,
                    format="%.2f"
                )

                months = st.number_input(
                    "Kỳ hạn gửi (tháng) *",
                    min_value=1,
                    max_value=600,
                    value=12,
                    step=1
                )

                submitted = st.form_submit_button(
                    "TÍNH TIỀN GỬI",
                    use_container_width=True
                )

            st.caption(
                "(*) Nội dung bắt buộc. Lãi suất được nhập theo năm."
            )

            if submitted:

                if principal <= 0:
                    st.error("Vui lòng nhập số tiền gửi lớn hơn 0.")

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
                    st.session_state.history.insert(0, result)

                    st.success("Đã tính toán thành công!")

    with right:

        st.markdown("### Kết quả tính toán")

        if st.session_state.latest_result:

            r = st.session_state.latest_result

            st.markdown(f"""
            <div class="result-card">
                <div class="result-label">
                    SỐ TIỀN LÃI NHẬN ĐƯỢC
                </div>

                <div class="result-number">
                    {format_money(r['interest'])}
                </div>

                <div class="result-caption">
                    Tiền lãi dự kiến khi kết thúc kỳ hạn
                </div>

                <hr style="border-color:rgba(255,255,255,0.2);
                           margin-top:22px;margin-bottom:20px;">

                <div class="result-row">
                    <span>Số tiền gốc</span>
                    <b>{format_money(r['principal'])}</b>
                </div>

                <div class="result-row">
                    <span>Lãi suất</span>
                    <b>{r['rate']:.2f}%/năm</b>
                </div>

                <div class="result-row">
                    <span>Kỳ hạn</span>
                    <b>{r['months']} tháng</b>
                </div>

                <hr style="border-color:rgba(255,255,255,0.2);
                           margin-top:20px;margin-bottom:18px;">

                <div class="result-label">
                    TỔNG TIỀN NHẬN ĐƯỢC KHI ĐẾN HẠN
                </div>

                <div class="result-number">
                    {format_money(r['total'])}
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.download_button(
                "Tải kết quả dưới dạng CSV",
                data=pd.DataFrame([{
                    "Tiền gốc": r["principal"],
                    "Lãi suất (%/năm)": r["rate"],
                    "Kỳ hạn (tháng)": r["months"],
                    "Tiền lãi": r["interest"],
                    "Tổng tiền": r["total"],
                    "Thời gian": r["date"]
                }]).to_csv(index=False).encode("utf-8-sig"),
                file_name="nova_bank_result.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:

            st.info(
                "Kết quả sẽ xuất hiện tại đây sau khi bạn "
                "nhấn nút TÍNH TIỀN GỬI."
            )

    st.markdown("---")

    st.markdown("### Công thức tính lãi suất tiết kiệm")

    st.markdown("""
    **Số tiền lãi tiết kiệm = Số tiền gửi × Lãi suất (% năm) / 12 × Kỳ hạn gửi**
    """)

    st.latex(
        r"I=P\\times\\frac{r}{12}\\times n"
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
            "Bạn gửi 50.000.000 VNĐ trong 12 tháng "
            "với lãi suất 6%/năm."
        )

        st.latex(
            r"I=50.000.000\\times\\frac{6}{100}\\div12\\times12"
        )

        st.success(
            "Tiền lãi = 3.000.000 VNĐ. "
            "Tổng tiền đến hạn = 53.000.000 VNĐ."
        )

    st.warning(
        "Kết quả chỉ mang tính chất tham khảo, sử dụng phương pháp "
        "tính lãi đơn và giả định trả lãi cuối kỳ. "
        "Số tiền thực tế có thể khác do quy tắc tính ngày, "
        "làm tròn, lịch trả lãi và chính sách của từng ngân hàng."
    )


# =====================================================
# 8. NOVA AI
# =====================================================

elif route == "ai":

    st.markdown(
        '<div class="page-title">NOVA AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Trợ lý hỗ trợ giải thích công thức và kiến thức tiền gửi.'
        '</div>',
        unsafe_allow_html=True
    )

    api_key = get_api_key()

    if not GEMINI_AVAILABLE:

        st.error(
            "Chưa cài thư viện google-genai. "
            "Hãy chạy pip install -r requirements.txt."
        )

    elif not api_key:

        st.warning(
            "Chưa cấu hình GEMINI_API_KEY trong Streamlit Secrets."
        )

    else:

        for msg in st.session_state.chat_history:

            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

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

            r = st.session_state.latest_result

            if r:

                context = f"""
                Kết quả tính gần nhất:
                Tiền gốc: {format_money(r['principal'])}
                Lãi suất: {r['rate']}%/năm
                Kỳ hạn: {r['months']} tháng
                Tiền lãi: {format_money(r['interest'])}
                Tổng tiền: {format_money(r['total'])}
                """

            else:

                context = "Người dùng chưa tính tiền gửi."

            system_instruction = f"""
            Bạn là NOVA AI, trợ lý kiến thức tiết kiệm.

            Hãy:
            - Trả lời bằng tiếng Việt.
            - Giải thích rõ ràng, dễ hiểu.
            - Hỗ trợ công thức và khái niệm lãi suất.
            - Không tự bịa lãi suất ngân hàng.
            - Không yêu cầu mật khẩu hoặc mã OTP.
            - Không khẳng định kết quả tham khảo là cam kết ngân hàng.

            {context}
            """

            try:

                with st.chat_message("assistant"):

                    with st.spinner("NOVA AI đang suy nghĩ..."):

                        client = genai.Client(api_key=api_key)

                        contents = []

                        for msg in st.session_state.chat_history:

                            role = (
                                "model"
                                if msg["role"] == "assistant"
                                else "user"
                            )

                            contents.append(
                                types.Content(
                                    role=role,
                                    parts=[
                                        types.Part.from_text(
                                            text=msg["content"]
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
                            "NOVA AI chưa tạo được câu trả lời."
                        )

                        st.markdown(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(
                    "Không thể kết nối AI. "
                    "Hãy kiểm tra API Key, model và hạn mức."
                )

                st.caption(str(e))

        if st.button("Xóa lịch sử trò chuyện"):

            st.session_state.chat_history = []
            st.rerun()


# =====================================================
# 9. HISTORY
# =====================================================

elif route == "history":

    st.markdown(
        '<div class="page-title">Lịch sử tính toán</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Các phép tính đã thực hiện trong phiên sử dụng hiện tại.'
        '</div>',
        unsafe_allow_html=True
    )

    if st.session_state.history:

        rows = []

        for r in st.session_state.history:

            rows.append({
                "Thời gian": r["date"],
                "Tiền gốc": format_money(r["principal"]),
                "Lãi suất": f"{r['rate']:.2f}%/năm",
                "Kỳ hạn": f"{r['months']} tháng",
                "Tiền lãi": format_money(r["interest"]),
                "Tổng tiền": format_money(r["total"])
            })

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

        if st.button("Xóa lịch sử tính toán"):

            st.session_state.history = []
            st.session_state.latest_result = None
            st.rerun()

    else:

        st.info(
            "Bạn chưa thực hiện phép tính nào."
        )


# =====================================================
# 10. FINANCIAL KNOWLEDGE
# =====================================================

elif route == "guide":

    st.markdown(
        '<div class="page-title">Kiến thức tiền gửi tiết kiệm</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">'
        'Một số khái niệm cơ bản giúp bạn hiểu cách tính tiền gửi.'
        '</div>',
        unsafe_allow_html=True
    )

    with st.expander("1. Lãi suất tiết kiệm là gì?"):

        st.write(
            "Là tỷ lệ phần trăm tiền lãi mà người gửi nhận được "
            "dựa trên số tiền gửi và thời gian gửi."
        )

    with st.expander("2. Tiền gửi có kỳ hạn là gì?"):

        st.write(
            "Là hình thức gửi tiền với thời gian gửi được "
            "thỏa thuận trước giữa người gửi và ngân hàng."
        )

    with st.expander("3. Tiền gửi không kỳ hạn là gì?"):

        st.write(
            "Là hình thức gửi tiền không xác định kỳ hạn cố định. "
            "Lãi suất và điều kiện áp dụng tùy theo ngân hàng."
        )

    with st.expander("4. Công thức tính lãi đơn"):

        st.latex(
            r"I=P\\times\\frac{r}{12}\\times n"
        )

        st.write(
            "Công thức này được sử dụng trong công cụ tính toán "
            "NOVA BANK để ước tính tiền lãi theo tháng."
        )

    st.info(
        "Các thông tin trong mục này phục vụ mục đích học tập "
        "và tham khảo."
    )


# =====================================================
# 11. FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <div style="font-size:22px;color:#10243A;
                font-weight:800;letter-spacing:4px;">
        NOVA<span style="color:#C5A46D;">.</span>
    </div>

    <div style="margin-top:8px;">
        DIGITAL BANKING EXPERIENCE
    </div>

    <div style="margin-top:8px;">
        © 2026 NOVA BANK · SMART SAVINGS CALCULATOR
    </div>
</div>
""", unsafe_allow_html=True)
