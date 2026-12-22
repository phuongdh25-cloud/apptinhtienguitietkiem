
import os
import uuid
from datetime import datetime

import pandas as pd
import streamlit as st

from google import genai
from google.genai import types

try:
    from supabase import create_client
except ImportError:
    create_client = None


# =========================================================
# 1. CẤU HÌNH ỨNG DỤNG
# =========================================================

st.set_page_config(
    page_title="NOVA BANK | Digital Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

CALCULATION_TABLE = "nova_calculations"
CHAT_TABLE = "nova_chat_messages"
GEMINI_MODEL = "gemini-3.8-flash"

if "nova_session_id" not in st.session_state:
    st.session_state.nova_session_id = str(uuid.uuid4())

if "nova_chat" not in st.session_state:
    st.session_state.nova_chat = []

if "nova_page" not in st.session_state:
    st.session_state.nova_page = "Tổng quan"

if "nova_result" not in st.session_state:
    st.session_state.nova_result = None


# =========================================================
# 2. CSS - LUXURY BANKING DESIGN
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --navy: #10243A;
    --navy2: #193650;
    --gold: #C5A46D;
    --cream: #F5F3EE;
    --white: #FFFFFF;
    --muted: #7C8794;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #F5F3EE;
    color: #10243A;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #10243A;
}

.hero {
    background: linear-gradient(120deg, #10243A, #193650);
    color: white;
    border-radius: 22px;
    padding: 42px;
    min-height: 260px;
    position: relative;
    overflow: hidden;
    box-shadow: 0 12px 35px rgba(16,36,58,.12);
}

.hero:after {
    content: "";
    position: absolute;
    width: 360px;
    height: 360px;
    border: 1px solid rgba(197,164,109,.35);
    border-radius: 50%;
    right: -90px;
    top: -150px;
    box-shadow: 0 0 0 35px rgba(197,164,109,.04),
                0 0 0 75px rgba(197,164,109,.03);
}

.hero-label {
    color: #D8C39D;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 3px;
}

.hero-title {
    color: white;
    font-family: 'Playfair Display', serif;
    font-size: 43px;
    margin: 15px 0 10px;
}

.hero-sub {
    color: #D7DEE5;
    font-size: 15px;
    max-width: 600px;
    line-height: 1.8;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 27px;
    font-weight: 600;
    margin-top: 25px;
    margin-bottom: 5px;
}

.section-sub {
    color: #7C8794;
    font-size: 13px;
    margin-bottom: 20px;
}

.metric-card {
    background: white;
    border: 1px solid #E9E5DC;
    border-radius: 17px;
    padding: 22px;
    min-height: 135px;
    box-shadow: 0 5px 18px rgba(16,36,58,.035);
}

.metric-label {
    color: #7C8794;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 13px;
}

.metric-value {
    color: #10243A;
    font-size: 25px;
    font-weight: 800;
}

.metric-note {
    color: #A18A60;
    font-size: 11px;
    margin-top: 8px;
}

.panel {
    background: white;
    border: 1px solid #E9E5DC;
    border-radius: 18px;
    padding: 25px;
    margin-bottom: 18px;
}

.gold-line {
    height: 3px;
    width: 48px;
    background: #C5A46D;
    margin: 12px 0 20px;
    border-radius: 5px;
}

.bank-card {
    background: linear-gradient(135deg, #10243A, #274763);
    color: white;
    border-radius: 20px;
    padding: 27px;
    min-height: 190px;
    box-shadow: 0 12px 25px rgba(16,36,58,.15);
}

.bank-card small {
    color: #D8C39D;
    letter-spacing: 2px;
}

.bank-card h2 {
    color: white;
    font-family: 'Playfair Display', serif;
    margin-top: 30px;
}

div.stButton > button {
    border-radius: 10px;
    border: 1px solid #C5A46D;
    background: #10243A;
    color: white;
    font-weight: 600;
    min-height: 43px;
}

div.stButton > button:hover {
    background: #C5A46D;
    border-color: #C5A46D;
    color: #10243A;
}

div[data-testid="stFormSubmitButton"] button {
    background: #10243A;
    color: white;
    border: none;
}

.stTextInput input, .stNumberInput input,
.stSelectbox div[data-baseweb="select"],
.stTextArea textarea {
    border-radius: 10px;
}

div[data-testid="stTabs"] button {
    font-weight: 600;
}

.footer {
    text-align: center;
    color: #8B929A;
    font-size: 11px;
    letter-spacing: 1.5px;
    padding: 30px 0 10px;
}

div[data-testid="stChatMessage"] {
    border-radius: 14px;
}

@media(max-width: 700px) {
    .hero { padding: 25px; }
    .hero-title { font-size: 30px; }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. HÀM TIỆN ÍCH
# =========================================================

def money(value):
    return f"{float(value):,.0f} VNĐ"


def convert_rate(rate, unit):
    rate = float(rate)

    if unit == "%/tháng":
        return rate * 12

    if unit == "%/ngày":
        return rate * 365

    return rate


def calculate_savings(principal, term_rate, non_term_rate, months):
    """
    Công thức lãi đơn minh họa:
    Lãi = Gốc x Lãi suất năm x Số tháng / 12
    """

    term_interest = principal * (term_rate / 100) * (months / 12)
    term_total = principal + term_interest

    non_term_interest = (
        principal * (non_term_rate / 100) * (months / 12)
    )
    non_term_total = principal + non_term_interest

    difference = term_total - non_term_total

    return {
        "principal": principal,
        "term_rate": term_rate,
        "non_term_rate": non_term_rate,
        "months": months,
        "term_interest": term_interest,
        "term_total": term_total,
        "non_term_interest": non_term_interest,
        "non_term_total": non_term_total,
        "difference": difference
    }


# =========================================================
# 4. KẾT NỐI SUPABASE
# =========================================================

def get_secret(name, default=""):
    try:
        value = st.secrets.get(name, default)
    except Exception:
        value = os.getenv(name, default)

    return str(value).strip() if value else default


@st.cache_resource
def get_supabase_client(url, key):
    if create_client is None:
        raise RuntimeError(
            "Chưa cài thư viện supabase. "
            "Hãy chạy pip install supabase."
        )

    return create_client(url, key)


def get_supabase():
    url = get_secret("SUPABASE_URL")
    key = get_secret("SUPABASE_KEY")

    if not key:
        key = get_secret("SUPABASE_ANON_KEY")

    if not url or not key:
        return None

    return get_supabase_client(url, key)


def save_calculation(data):
    try:
        supabase = get_supabase()

        if supabase is None:
            return False, "Chưa cấu hình Supabase."

        payload = {
            "session_id": st.session_state.nova_session_id,
            **data,
            "created_at": datetime.now().isoformat()
        }

        supabase.table(CALCULATION_TABLE).insert(payload).execute()
        return True, "Đã lưu lịch sử tính toán."

    except Exception as e:
        return False, str(e)


def load_calculations():
    try:
        supabase = get_supabase()

        if supabase is None:
            return [], "Chưa cấu hình Supabase."

        result = (
            supabase.table(CALCULATION_TABLE)
            .select("*")
            .eq("session_id", st.session_state.nova_session_id)
            .order("created_at", desc=True)
            .limit(100)
            .execute()
        )

        return result.data or [], None

    except Exception as e:
        return [], str(e)


def save_chat_message(role, content):
    try:
        supabase = get_supabase()

        if supabase is None:
            return False, "Chưa cấu hình Supabase."

        payload = {
            "session_id": st.session_state.nova_session_id,
            "role": role,
            "content": content
        }

        supabase.table(CHAT_TABLE).insert(payload).execute()
        return True, None

    except Exception as e:
        return False, str(e)


def load_chat_history():
    try:
        supabase = get_supabase()

        if supabase is None:
            return [], None

        result = (
            supabase.table(CHAT_TABLE)
            .select("role,content")
            .eq("session_id", st.session_state.nova_session_id)
            .order("created_at", desc=False)
            .limit(100)
            .execute()
        )

        return result.data or [], None

    except Exception as e:
        return [], str(e)


# =========================================================
# 5. KẾT NỐI GEMINI
# =========================================================

def get_gemini_key():
    return get_secret("GEMINI_API_KEY")


@st.cache_resource
def create_gemini_client(api_key):
    return genai.Client(api_key=api_key)


def ask_gemini(question, calculation=None, history=None):
    api_key = get_gemini_key()

    if not api_key:
        return (
            "Chưa tìm thấy GEMINI_API_KEY. "
            "Hãy kiểm tra file .streamlit/secrets.toml."
        )

    try:
        client = create_gemini_client(api_key)

        system_prompt = """
Bạn là NOVA AI, trợ lý tài chính của NOVA BANK.

Nhiệm vụ:
- Trả lời bằng tiếng Việt.
- Giải thích kiến thức tiết kiệm và tài chính cá nhân.
- Giải thích cách tính lãi đơn giản, dễ hiểu.
- Trình bày rõ ràng, có ví dụ khi phù hợp.
- Không tự bịa lãi suất hoặc chính sách ngân hàng.
- Không khẳng định lợi nhuận tương lai.
- Luôn nói rõ kết quả tính toán chỉ mang tính minh họa.
"""

        context = ""

        if calculation:
            context += f"""
DỮ LIỆU TÍNH TOÁN GẦN NHẤT:
- Số tiền gốc: {money(calculation['principal'])}
- Lãi suất có kỳ hạn: {calculation['term_rate']}%/năm
- Lãi suất không kỳ hạn: {calculation['non_term_rate']}%/năm
- Kỳ hạn: {calculation['months']} tháng
- Tiền lãi có kỳ hạn: {money(calculation['term_interest'])}
- Tổng tiền có kỳ hạn: {money(calculation['term_total'])}
"""

        prompt = f"""
{system_prompt}

{context}

LỊCH SỬ HỘI THOẠI:
{history or "Chưa có lịch sử."}

CÂU HỎI HIỆN TẠI:
{question}
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.5,
                max_output_tokens=1500
            )
        )

        answer = response.text

        if not answer:
            return "Gemini không trả về nội dung. Vui lòng thử lại."

        return answer.strip()

    except Exception as e:
        error = str(e)
        low = error.lower()

        if "api_key_invalid" in low or "invalid api key" in low:
            return "Lỗi API Key: GEMINI_API_KEY không hợp lệ."

        if "permission_denied" in low or "403" in error:
            return "Lỗi quyền truy cập Gemini (403). Kiểm tra API Key và quyền dự án."

        if "not_found" in low or "404" in error:
            return (
                f"Không tìm thấy model {GEMINI_MODEL} (404). "
                "Kiểm tra model và danh sách model được hỗ trợ."
            )

        if "resource_exhausted" in low or "429" in error:
            return (
                "Gemini đã vượt hạn mức hoặc giới hạn tốc độ gọi API (429). "
                "Kiểm tra quota và thử lại sau."
            )

        if "timeout" in low or "deadline" in low:
            return "Gemini phản hồi quá thời gian chờ. Vui lòng thử lại."

        return f"Lỗi Gemini API: {error}"


# =========================================================
# 6. ĐIỀU HƯỚNG
# =========================================================

st.markdown("""
<div style="display:flex;align-items:center;justify-content:space-between;
padding:8px 0 20px;flex-wrap:wrap;gap:10px;">
    <div>
        <span style="font-size:25px;font-weight:800;color:#10243A;">
            NOVA<span style="color:#C5A46D;">.</span>
        </span>
        <span style="font-size:10px;letter-spacing:2px;color:#7C8794;">
            DIGITAL BANKING
        </span>
    </div>
    <div style="font-size:11px;letter-spacing:2px;color:#A18A60;">
        SIMPLICITY · TRANSPARENCY · SMART SAVINGS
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

nav_cols = st.columns(len(pages))

for i, page in enumerate(pages):
    with nav_cols[i]:
        if st.button(
            page,
            key=f"nav_{i}",
            use_container_width=True,
            type="primary" if st.session_state.nova_page == page else "secondary"
        ):
            st.session_state.nova_page = page
            st.rerun()


st.divider()


# =========================================================
# 7. TRANG TỔNG QUAN
# =========================================================

if st.session_state.nova_page == "Tổng quan":

    st.markdown("""
    <div class="hero">
        <div class="hero-label">WELCOME TO NOVA BANK</div>
        <div class="hero-title">Your Savings, Smarter.</div>
        <div class="hero-sub">
            Trải nghiệm công cụ tính toán tiền gửi tiết kiệm thông minh.
            Theo dõi dòng tiền, ước tính lợi nhuận và chủ động hơn
            trong kế hoạch tài chính cá nhân.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Tổng quan tài chính</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Thông tin từ các lần tính toán trong phiên hiện tại.</div>',
        unsafe_allow_html=True
    )

    records, error = load_calculations()

    if records:
        df = pd.DataFrame(records)
        total_calculations = len(df)
        latest = records[0]
        latest_total = float(latest.get("term_total", 0))
        latest_interest = float(latest.get("term_interest", 0))
    else:
        total_calculations = 0
        latest_total = 0
        latest_interest = 0

    m1, m2, m3 = st.columns(3)

    with m1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">SỐ LẦN TÍNH TOÁN</div>
            <div class="metric-value">{total_calculations}</div>
            <div class="metric-note">Lịch sử trong phiên hiện tại</div>
        </div>
        """, unsafe_allow_html=True)

    with m2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">TỔNG TIỀN DỰ KIẾN GẦN NHẤT</div>
            <div class="metric-value" style="font-size:20px;">
                {money(latest_total)}
            </div>
            <div class="metric-note">Theo kết quả tính gần nhất</div>
        </div>
        """, unsafe_allow_html=True)

    with m3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">TIỀN LÃI DỰ KIẾN GẦN NHẤT</div>
            <div class="metric-value" style="font-size:20px;">
                {money(latest_interest)}
            </div>
            <div class="metric-note">Lãi đơn minh họa</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">Dịch vụ NOVA BANK</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Chọn một chức năng để bắt đầu.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="panel">
            <div style="font-size:28px;">🏦</div>
            <h3>Tính lãi tiết kiệm</h3>
            <p style="color:#7C8794;font-size:13px;">
                Ước tính tiền lãi và tổng tiền nhận được.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Mở công cụ tính lãi", key="open_calc", use_container_width=True):
            st.session_state.nova_page = "Tính lãi tiết kiệm"
            st.rerun()

    with c2:
        st.markdown("""
        <div class="panel">
            <div style="font-size:28px;">🤖</div>
            <h3>NOVA AI</h3>
            <p style="color:#7C8794;font-size:13px;">
                Hỏi đáp kiến thức tài chính cùng trợ lý AI.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Trò chuyện với NOVA AI", key="open_ai", use_container_width=True):
            st.session_state.nova_page = "NOVA AI"
            st.rerun()

    with c3:
        st.markdown("""
        <div class="panel">
            <div style="font-size:28px;">📊</div>
            <h3>Lịch sử giao dịch</h3>
            <p style="color:#7C8794;font-size:13px;">
                Xem lại các lần tính toán đã lưu.
            </p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Xem lịch sử", key="open_history", use_container_width=True):
            st.session_state.nova_page = "Lịch sử"
            st.rerun()

    if error:
        with st.expander("Chi tiết kết nối Supabase"):
            st.error(error)


# =========================================================
# 8. TRANG TÍNH LÃI
# =========================================================

elif st.session_state.nova_page == "Tính lãi tiết kiệm":

    st.markdown('<div class="section-title">Savings Calculator</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Công cụ ước tính tiền gửi tiết kiệm NOVA BANK.</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1.15, 0.85], gap="large")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Thông tin khoản tiền gửi")

        with st.form("nova_calculator_form"):

            principal = st.number_input(
                "Số tiền gửi (VNĐ)",
                min_value=0.0,
                value=10000000.0,
                step=1000000.0,
                format="%.0f"
            )

            st.markdown("**Lãi suất có kỳ hạn**")

            c1, c2 = st.columns(2)

            with c1:
                term_rate = st.number_input(
                    "Lãi suất",
                    min_value=0.0,
                    value=5.0,
                    step=0.1,
                    format="%.2f"
                )

            with c2:
                term_unit = st.selectbox(
                    "Đơn vị",
                    ["%/năm", "%/tháng", "%/ngày"],
                    key="term_unit"
                )

            st.markdown("**Lãi suất không kỳ hạn**")

            c3, c4 = st.columns(2)

            with c3:
                non_term_rate = st.number_input(
                    "Lãi suất",
                    min_value=0.0,
                    value=0.2,
                    step=0.05,
                    format="%.2f"
                )

            with c4:
                non_term_unit = st.selectbox(
                    "Đơn vị",
                    ["%/năm", "%/tháng", "%/ngày"],
                    key="non_term_unit"
                )

            months = st.number_input(
                "Kỳ hạn gửi (tháng)",
                min_value=1,
                max_value=120,
                value=12,
                step=1
            )

            submitted = st.form_submit_button(
                "TÍNH TOÁN NGAY",
                use_container_width=True
            )

        st.markdown('</div>', unsafe_allow_html=True)

        if submitted:
            if principal <= 0:
                st.error("Số tiền gửi phải lớn hơn 0.")
            else:
                annual_term = convert_rate(term_rate, term_unit)
                annual_non_term = convert_rate(non_term_rate, non_term_unit)

                result = calculate_savings(
                    principal,
                    annual_term,
                    annual_non_term,
                    int(months)
                )

                st.session_state.nova_result = result

                saved, message = save_calculation(result)

                if saved:
                    st.success("Đã tính toán và lưu lịch sử.")
                else:
                    st.warning(
                        "Đã tính toán nhưng chưa lưu được lên Supabase: "
                        + message
                    )

    with right:
        result = st.session_state.nova_result

        if result:
            st.markdown("""
            <div class="bank-card">
                <small>NOVA BANK · SAVINGS ESTIMATE</small>
                <h2>Estimated Balance</h2>
                <p style="color:#D7DEE5;font-size:12px;">
                    Tổng tiền dự kiến sau kỳ hạn
                </p>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">TỔNG TIỀN DỰ KIẾN</div>
                <div class="metric-value">{money(result['term_total'])}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">TIỀN GỐC BAN ĐẦU</div>
                <div class="metric-value">{money(result['principal'])}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">TIỀN LÃI CÓ KỲ HẠN</div>
                <div class="metric-value">{money(result['term_interest'])}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)

            comparison = pd.DataFrame({
                "Hình thức": ["Có kỳ hạn", "Không kỳ hạn"],
                "Tiền gốc": [
                    result["principal"],
                    result["principal"]
                ],
                "Tiền lãi": [
                    result["term_interest"],
                    result["non_term_interest"]
                ],
                "Tổng tiền": [
                    result["term_total"],
                    result["non_term_total"]
                ]
            })

            st.subheader("So sánh kết quả")
            st.dataframe(
                comparison.style.format({
                    "Tiền gốc": "{:,.0f} VNĐ",
                    "Tiền lãi": "{:,.0f} VNĐ",
                    "Tổng tiền": "{:,.0f} VNĐ"
                }),
                use_container_width=True,
                hide_index=True
            )

            csv = comparison.to_csv(index=False).encode("utf-8-sig")

            st.download_button(
                "Tải kết quả CSV",
                data=csv,
                file_name="nova_bank_calculation.csv",
                mime="text/csv",
                use_container_width=True
            )

        else:
            st.markdown("""
            <div class="panel" style="text-align:center;padding:55px 20px;">
                <div style="font-size:45px;">📈</div>
                <h3>Chưa có kết quả</h3>
                <p style="color:#7C8794;font-size:13px;">
                    Nhập thông tin khoản tiền gửi để xem kết quả ước tính.
                </p>
            </div>
            """, unsafe_allow_html=True)

    st.info(
        "Lưu ý: Đây là công cụ tính lãi đơn mang tính minh họa. "
        "Kết quả thực tế có thể khác do cách tính ngày, "
        "lãi nhập gốc, thuế và điều kiện sản phẩm của ngân hàng."
    )


# =========================================================
# 9. TRANG NOVA AI
# =========================================================

elif st.session_state.nova_page == "NOVA AI":

    st.markdown('<div class="section-title">NOVA AI Assistant</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Trợ lý kiến thức tài chính thông minh.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div class="hero" style="min-height:150px;padding:28px;">
        <div class="hero-label">NOVA INTELLIGENCE</div>
        <div class="hero-title" style="font-size:32px;">
            Ask. Learn. Plan.
        </div>
        <div class="hero-sub">
            Đặt câu hỏi về tiết kiệm, lãi suất và kiến thức tài chính cá nhân.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.nova_chat:
        old_messages, chat_error = load_chat_history()

        if old_messages:
            st.session_state.nova_chat = [
                {
                    "role": item["role"],
                    "content": item["content"]
                }
                for item in old_messages
            ]

    for message in st.session_state.nova_chat:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input("Nhập câu hỏi của bạn cho NOVA AI...")

    if question:
        st.session_state.nova_chat.append({
            "role": "user",
            "content": question
        })

        save_chat_message("user", question)

        with st.chat_message("user"):
            st.markdown(question)

        history_text = "\n".join(
            [
                f"{m['role']}: {m['content']}"
                for m in st.session_state.nova_chat[-10:-1]
            ]
        )

        with st.chat_message("assistant"):
            with st.spinner("NOVA AI đang suy nghĩ..."):
                answer = ask_gemini(
                    question,
                    calculation=st.session_state.nova_result,
                    history=history_text
                )

            st.markdown(answer)

        st.session_state.nova_chat.append({
            "role": "assistant",
            "content": answer
        })

        save_chat_message("assistant", answer)


# =========================================================
# 10. TRANG LỊCH SỬ
# =========================================================

elif st.session_state.nova_page == "Lịch sử":

    st.markdown('<div class="section-title">Calculation History</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Danh sách các lần tính toán đã lưu.</div>',
        unsafe_allow_html=True
    )

    records, error = load_calculations()

    if error:
        st.error("Không thể tải dữ liệu từ Supabase.")
        st.code(error)

    elif records:
        df = pd.DataFrame(records)

        columns = [
            "created_at",
            "principal",
            "term_rate",
            "non_term_rate",
            "months",
            "term_interest",
            "term_total"
        ]

        df = df[[c for c in columns if c in df.columns]]

        rename = {
            "created_at": "Thời gian",
            "principal": "Tiền gốc",
            "term_rate": "Lãi suất kỳ hạn (%/năm)",
            "non_term_rate": "Lãi suất không kỳ hạn (%/năm)",
            "months": "Kỳ hạn (tháng)",
            "term_interest": "Tiền lãi",
            "term_total": "Tổng tiền"
        }

        df = df.rename(columns=rename)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "Xuất lịch sử CSV",
            data=csv,
            file_name="nova_bank_history.csv",
            mime="text/csv"
        )

    else:
        st.info("Chưa có lịch sử tính toán trong phiên hiện tại.")


# =========================================================
# 11. TRANG KIẾN THỨC
# =========================================================

elif st.session_state.nova_page == "Kiến thức":

    st.markdown('<div class="section-title">Financial Knowledge</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-sub">Một số kiến thức cơ bản về tiền gửi tiết kiệm.</div>',
        unsafe_allow_html=True
    )

    topics = [
        (
            "Lãi suất tiết kiệm là gì?",
            "Lãi suất tiết kiệm là tỷ lệ phần trăm tiền lãi "
            "người gửi có thể nhận được dựa trên số tiền gửi "
            "và thời gian gửi theo điều kiện của ngân hàng."
        ),
        (
            "Lãi suất có kỳ hạn",
            "Đây là mức lãi suất áp dụng cho khoản tiền gửi "
            "với thời gian xác định. Người gửi cần tuân thủ "
            "điều kiện rút tiền trước hạn của sản phẩm."
        ),
        (
            "Lãi suất không kỳ hạn",
            "Đây là hình thức gửi tiền không xác định trước "
            "thời gian gửi. Lãi suất thường thấp hơn hình thức "
            "có kỳ hạn."
        ),
        (
            "Lãi đơn là gì?",
            "Lãi đơn được tính dựa trên số tiền gốc ban đầu. "
            "Công thức minh họa: Tiền lãi = Tiền gốc × "
            "Lãi suất năm × Số tháng / 12."
        ),
        (
            "Cần lưu ý gì khi gửi tiết kiệm?",
            "Cần tìm hiểu lãi suất, kỳ hạn, cách trả lãi, "
            "điều kiện rút trước hạn và các quy định của ngân hàng."
        )
    ]

    for title, content in topics:
        with st.expander(title):
            st.write(content)

    st.markdown("""
    <div class="panel">
        <h3 style="font-family:'Playfair Display',serif;">
            Smart Savings Starts With Knowledge.
        </h3>
        <p style="color:#7C8794;">
            Hiểu rõ sản phẩm tiết kiệm là bước đầu để lập kế hoạch
            tài chính cá nhân hiệu quả.
        </p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# 12. FOOTER
# =========================================================

st.markdown("""
<div class="footer">
    <b style="color:#10243A;">NOVA.</b><br>
    DIGITAL BANKING EXPERIENCE<br><br>
    © 2026 NOVA BANK · SMART SAVINGS CALCULATOR<br>
    SIMPLICITY · TRANSPARENCY · SMART SAVINGS
</div>
""", unsafe_allow_html=True)
