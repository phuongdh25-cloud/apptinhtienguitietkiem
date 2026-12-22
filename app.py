
import os
import uuid
import html
from datetime import datetime

import pandas as pd
import streamlit as st

# =========================================================
# 1. CẤU HÌNH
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

CALCULATION_TABLE = "nova_calculations"
CHAT_TABLE = "nova_chat_messages"
GEMINI_MODEL = "gemini-2.5-flash"


# =========================================================
# 2. THƯ VIỆN VÀ SECRETS
# =========================================================

try:
    from supabase import create_client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

try:
    from google import genai
    from google.genai import types
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


def get_secret(name, default=""):
    try:
        value = st.secrets.get(name, default)
        if value:
            return str(value).strip()
    except Exception:
        pass

    return os.getenv(name, default)


def get_session_id():
    if "nova_session_id" not in st.session_state:
        st.session_state.nova_session_id = str(uuid.uuid4())

    return st.session_state.nova_session_id


# =========================================================
# 3. KẾT NỐI SUPABASE
# =========================================================

@st.cache_resource
def create_supabase_client(url, key):
    return create_client(url, key)


def get_supabase():
    if not SUPABASE_AVAILABLE:
        raise RuntimeError(
            "Chưa cài thư viện supabase. "
            "Hãy chạy pip install -r requirements.txt."
        )

    url = get_secret("SUPABASE_URL")

    # Ưu tiên service role key cho ứng dụng demo chạy
    # phía máy chủ Streamlit. Không đưa key này lên GitHub.
    key = (
        get_secret("SUPABASE_SERVICE_ROLE_KEY")
        or get_secret("SUPABASE_KEY")
        or get_secret("SUPABASE_ANON_KEY")
    )

    if not url or not key:
        raise RuntimeError(
            "Thiếu SUPABASE_URL hoặc Supabase key trong "
            ".streamlit/secrets.toml."
        )

    return create_supabase_client(url, key)


def save_calculation_to_supabase(data):
    db = get_supabase()

    payload = {
        "session_id": get_session_id(),
        "principal": float(data["principal"]),
        "term_rate": float(data["term_rate"]),
        "non_term_rate": float(data["non_term_rate"]),
        "months": int(data["months"]),
        "term_interest": float(data["term_interest"]),
        "term_total": float(data["term_total"]),
        "non_term_interest": float(data["non_term_interest"]),
        "non_term_total": float(data["non_term_total"]),
        "difference": float(data["difference"])
    }

    response = (
        db.table(CALCULATION_TABLE)
        .insert(payload)
        .execute()
    )

    return response.data or []


def load_calculations_from_supabase():
    db = get_supabase()

    response = (
        db.table(CALCULATION_TABLE)
        .select("*")
        .eq("session_id", get_session_id())
        .order("created_at", desc=True)
        .limit(500)
        .execute()
    )

    return response.data or []


def delete_calculations_from_supabase():
    db = get_supabase()

    return (
        db.table(CALCULATION_TABLE)
        .delete()
        .eq("session_id", get_session_id())
        .execute()
    )


def save_chat_message(role, content):
    db = get_supabase()

    payload = {
        "session_id": get_session_id(),
        "role": role,
        "content": content
    }

    return (
        db.table(CHAT_TABLE)
        .insert(payload)
        .execute()
    )


def load_chat_messages_from_supabase():
    db = get_supabase()

    response = (
        db.table(CHAT_TABLE)
        .select("*")
        .eq("session_id", get_session_id())
        .order("created_at", desc=False)
        .limit(500)
        .execute()
    )

    return response.data or []


def delete_chat_messages_from_supabase():
    db = get_supabase()

    return (
        db.table(CHAT_TABLE)
        .delete()
        .eq("session_id", get_session_id())
        .execute()
    )


# =========================================================
# 4. HÀM TIỆN ÍCH
# =========================================================

def money(value):
    return f"{float(value):,.0f} VNĐ"


def annual_rate(rate, unit):
    if unit == "%/năm":
        return rate
    if unit == "%/tháng":
        return rate * 12
    if unit == "%/ngày":
        return rate * 365
    return rate


def calculate_interest(principal, rate, months):
    interest = principal * (rate / 100) * months / 12
    return interest, principal + interest


def calculate_non_term_interest(principal, rate, months):
    days = months * 365 / 12
    interest = principal * (rate / 100) * days / 365
    return interest, principal + interest


def format_datetime(value):
    if not value:
        return ""

    try:
        return datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        ).astimezone().strftime("%d/%m/%Y %H:%M")
    except Exception:
        return str(value)


def safe_float(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


# =========================================================
# 5. GEMINI AI
# =========================================================

def get_gemini_client():
    if not GEMINI_AVAILABLE:
        raise RuntimeError(
            "Chưa cài google-genai. "
            "Hãy chạy pip install -r requirements.txt."
        )

    api_key = get_secret("GEMINI_API_KEY")

    if not api_key:
        raise RuntimeError(
            "Chưa cấu hình GEMINI_API_KEY trong secrets.toml."
        )

    return genai.Client(api_key=api_key)


def ask_gemini(question, chat_history):
    client = get_gemini_client()

    latest = st.session_state.get("latest_result")

    if latest:
        calculation_context = f"""
        Kết quả tính toán gần nhất:
        - Tiền gốc: {money(latest['principal'])}
        - Lãi suất có kỳ hạn: {latest['term_rate']}%/năm
        - Lãi suất không kỳ hạn: {latest['non_term_rate']}%/năm
        - Kỳ hạn: {latest['months']} tháng
        - Tiền lãi có kỳ hạn: {money(latest['term_interest'])}
        - Tổng tiền có kỳ hạn: {money(latest['term_total'])}
        """
    else:
        calculation_context = "Người dùng chưa thực hiện tính toán."

    system_instruction = f"""
    Bạn là NOVA AI, trợ lý kiến thức tiết kiệm của NOVA BANK.

    Quy tắc:
    - Trả lời bằng tiếng Việt.
    - Giải thích đơn giản, rõ ràng, lịch sự.
    - Hỗ trợ kiến thức về tiền gửi và lãi suất.
    - Không tự bịa lãi suất hoặc chính sách ngân hàng.
    - Không cam kết lợi nhuận.
    - Không yêu cầu mật khẩu, OTP hoặc thông tin đăng nhập.
    - Nếu cần thông tin mới nhất, hãy khuyên người dùng
      kiểm tra nguồn chính thức của ngân hàng.

    {calculation_context}
    """

    contents = []

    for message in chat_history:
        role = (
            "model"
            if message.get("role") == "assistant"
            else "user"
        )

        contents.append(
            types.Content(
                role=role,
                parts=[
                    types.Part.from_text(
                        text=str(message.get("content", ""))
                    )
                ]
            )
        )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=question)]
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
# 6. CSS GIAO DIỆN
# =========================================================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

:root {
    --navy: #10243A;
    --gold: #C5A46D;
    --cream: #F5F3EE;
    --border: #E4E0D8;
}

.stApp {
    background: var(--cream);
    color: #243447;
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1350px;
    padding-top: 1.5rem;
    padding-bottom: 3rem;
}

#MainMenu, footer {
    visibility: hidden;
}

.nova-header {
    min-height: 115px;
    background: var(--navy);
    padding: 24px 38px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-sizing: border-box;
    border-radius: 12px 12px 0 0;
}

.nova-logo {
    color: white;
    font-size: 35px;
    font-weight: 800;
    letter-spacing: 7px;
}

.nova-caption {
    color: #D7BD91;
    font-size: 10px;
    letter-spacing: 4px;
    margin-top: 7px;
}

.nova-header-right {
    color: #D7BD91;
    font-size: 11px;
    letter-spacing: 3px;
    font-weight: 600;
}

.page-title {
    color: var(--navy);
    font-family: 'Playfair Display', serif;
    font-size: 37px;
    font-weight: 600;
    margin-bottom: 8px;
}

.page-subtitle {
    color: #7B8794;
    font-size: 15px;
    line-height: 1.8;
    margin-bottom: 28px;
}

.nova-hero {
    min-height: 310px;
    padding: 48px;
    box-sizing: border-box;
    border-radius: 14px;
    margin: 32px 0 38px;
    background:
        linear-gradient(90deg, rgba(16,36,58,.96), rgba(16,36,58,.60)),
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
    max-width: 700px;
    margin-top: 15px;
}

.overview-card {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 230px;
    padding: 27px;
    box-sizing: border-box;
    background: white;
    border: 1px solid var(--border);
    border-radius: 13px;
    text-decoration: none !important;
    transition: .2s ease;
    margin-bottom: 18px;
}

.overview-card:hover {
    border-color: var(--gold);
    transform: translateY(-3px);
    box-shadow: 0 10px 25px rgba(16,36,58,.08);
}

.overview-card h2 {
    color: var(--navy) !important;
    font-size: 21px;
    margin: 0 0 15px;
}

.overview-card p {
    color: #526171;
    font-size: 14px;
    line-height: 1.8;
}

.card-action {
    display: block;
    background: var(--navy);
    color: white;
    text-align: center;
    padding: 13px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    margin-top: 18px;
}

.calculator-result {
    background: linear-gradient(120deg, #10243A, #1B3550);
    border-radius: 14px;
    padding: 30px;
    color: white;
    margin: 22px 0;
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
    margin: 12px 0;
    overflow-wrap: anywhere;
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

.stButton > button,
.stFormSubmitButton > button,
.stDownloadButton > button {
    background: var(--navy);
    color: white;
    border: 1px solid var(--navy);
    border-radius: 8px;
    min-height: 43px;
    font-weight: 600;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    background: var(--gold);
    color: var(--navy);
    border-color: var(--gold);
}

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

    .result-number {
        font-size: 27px;
    }
}
</style>
""")


# =========================================================
# 7. KHỞI TẠO SESSION
# =========================================================

get_session_id()

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None


# =========================================================
# 8. HEADER VÀ ĐIỀU HƯỚNG
# =========================================================

st.html("""
<div class="nova-header">
    <div>
        <div class="nova-logo">NOVA<span style="color:#C5A46D;">.</span></div>
        <div class="nova-caption">DIGITAL BANKING</div>
    </div>
    <div class="nova-header-right">SMART SAVINGS EXPERIENCE</div>
</div>
""")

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
    label for label, value in pages.items()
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
# 9. TỔNG QUAN
# =========================================================

if route == "overview":

    st.html("""
    <div class="nova-hero">
        <div class="hero-label">WELCOME TO NOVA BANK</div>
        <div class="hero-title">Save Smarter.<br>Live Better.</div>
        <div class="hero-text">
            NOVA BANK mang đến trải nghiệm tính toán tiền gửi
            tiết kiệm đơn giản, trực quan và hiện đại.
            Khám phá các tiện ích để hiểu rõ hơn về khoản
            tiền tiết kiệm của bạn.
        </div>
    </div>
    <div class="page-title">Chào mừng đến với NOVA BANK</div>
    <div class="page-subtitle">
        Khám phá các tiện ích quản lý và tìm hiểu tiền gửi tiết kiệm.
    </div>
    """)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.html("""
        <a href="?page=calculator" class="overview-card">
            <div>
                <h2>◇ Tính lãi tiết kiệm</h2>
                <p>Nhập số tiền gửi, lãi suất và kỳ hạn để ước tính
                tiền lãi và tổng tiền nhận được khi đến hạn.</p>
            </div>
            <div class="card-action">Mở công cụ tính lãi →</div>
        </a>
        """)

    with col2:
        st.html("""
        <a href="?page=ai" class="overview-card">
            <div>
                <h2>◇ NOVA AI Assistant</h2>
                <p>Trò chuyện với trợ lý AI để tìm hiểu công thức,
                lãi suất và kiến thức tiết kiệm cơ bản.</p>
            </div>
            <div class="card-action">Trò chuyện với NOVA AI →</div>
        </a>
        """)

    col3, col4 = st.columns(2, gap="large")

    with col3:
        st.html("""
        <a href="?page=history" class="overview-card">
            <div>
                <h2>◇ Lịch sử tính toán</h2>
                <p>Theo dõi và xem lại các kết quả tính toán
                tiền gửi đã lưu trên hệ thống.</p>
            </div>
            <div class="card-action">Xem lịch sử →</div>
        </a>
        """)

    with col4:
        st.html("""
        <a href="?page=guide" class="overview-card">
            <div>
                <h2>◇ Kiến thức tài chính</h2>
                <p>Tìm hiểu lãi suất, tiền gửi có kỳ hạn,
                tiền gửi không kỳ hạn và công thức tính lãi.</p>
            </div>
            <div class="card-action">Khám phá kiến thức →</div>
        </a>
        """)

    st.markdown("### Tổng quan dữ liệu")

    try:
        saved = load_calculations_from_supabase()

        if saved:
            latest = saved[0]

            c1, c2, c3 = st.columns(3)

            c1.metric("Số lần tính toán", len(saved))
            c2.metric(
                "Tiền lãi gần nhất",
                money(latest.get("term_interest", 0))
            )
            c3.metric(
                "Tổng tiền dự kiến",
                money(latest.get("term_total", 0))
            )

        else:
            st.info(
                "Chưa có dữ liệu tính toán. "
                "Hãy sử dụng công cụ tính lãi để tạo dữ liệu đầu tiên."
            )

    except Exception as error:
        st.warning("Chưa thể tải dữ liệu tổng quan từ Supabase.")
        with st.expander("Xem chi tiết lỗi"):
            st.code(str(error))


# =========================================================
# 10. MÁY TÍNH LÃI TIẾT KIỆM
# =========================================================

elif route == "calculator":

    st.markdown(
        '<div class="page-title">Công cụ tính lãi tiền gửi tiết kiệm</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">Tính toán và so sánh tiền lãi giữa hình thức gửi có kỳ hạn và không kỳ hạn.</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Thông tin khoản tiền gửi")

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
                    ["%/năm", "%/tháng", "%/ngày"]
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
                    ["%/năm", "%/tháng", "%/ngày"]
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
                term_rate = annual_rate(term_rate_input, term_unit)
                non_term_rate = annual_rate(
                    non_term_rate_input,
                    non_term_unit
                )

                term_interest, term_total = calculate_interest(
                    principal,
                    term_rate,
                    months
                )

                non_term_interest, non_term_total = (
                    calculate_non_term_interest(
                        principal,
                        non_term_rate,
                        months
                    )
                )

                result = {
                    "principal": float(principal),
                    "term_rate": float(term_rate),
                    "non_term_rate": float(non_term_rate),
                    "months": int(months),
                    "term_interest": float(term_interest),
                    "term_total": float(term_total),
                    "non_term_interest": float(non_term_interest),
                    "non_term_total": float(non_term_total),
                    "difference": float(
                        term_interest - non_term_interest
                    )
                }

                st.session_state.latest_result = result

                try:
                    save_calculation_to_supabase(result)
                    st.success(
                        "Tính toán thành công! "
                        "Kết quả đã được lưu trên Supabase."
                    )

                except Exception as error:
                    st.error(
                        "Đã tính được kết quả nhưng chưa lưu được "
                        "lên Supabase."
                    )
                    st.caption(str(error))

    result = st.session_state.latest_result

    if result:

        st.markdown("### Kết quả tính toán")

        st.html(f"""
        <div class="calculator-result">
            <div class="result-label">TỔNG TIỀN CÓ KỲ HẠN DỰ KIẾN</div>
            <div class="result-number">{money(result["term_total"])}</div>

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

            <hr style="border-color:rgba(255,255,255,.2);margin:22px 0;">

            <div class="result-label">SO SÁNH VỚI HÌNH THỨC KHÔNG KỲ HẠN</div>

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
        </div>
        """)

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

        st.markdown("### Bảng so sánh")

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "↓ Tải kết quả CSV",
            data=comparison.to_csv(
                index=False
            ).encode("utf-8-sig"),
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

    st.latex(r"I=P\times\frac{r}{100}\times\frac{n}{12}")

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
        "Kết quả thực tế có thể khác do cách tính ngày, lịch trả lãi "
        "và điều kiện sản phẩm."
    )


# =========================================================
# 11. NOVA AI
# =========================================================

elif route == "ai":

    st.markdown(
        '<div class="page-title">NOVA AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">Trợ lý AI hỗ trợ giải đáp kiến thức và công thức liên quan đến tiền gửi tiết kiệm.</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="background:white;border:1px solid #E4E0D8;
                border-radius:12px;padding:22px;margin-bottom:20px;">
        <h3 style="color:#10243A;margin-top:0;">✦ Xin chào, tôi là NOVA AI</h3>
        <p>Tôi có thể giúp bạn tìm hiểu về lãi suất, cách tính tiền gửi
        và các khái niệm tài chính cơ bản.</p>
    </div>
    """, unsafe_allow_html=True)

    try:
        chat_messages = load_chat_messages_from_supabase()

        for message in chat_messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input("Nhập câu hỏi của bạn...")

        if question:
            with st.chat_message("user"):
                st.markdown(question)

            try:
                with st.chat_message("assistant"):
                    with st.spinner("NOVA AI đang suy nghĩ..."):
                        answer = ask_gemini(question, chat_messages)

                    st.markdown(answer)

                save_chat_message("user", question)
                save_chat_message("assistant", answer)

            except Exception as error:
                st.error(
                    "Không thể tạo câu trả lời. "
                    "Hãy kiểm tra Gemini API Key, model và hạn mức API."
                )
                st.caption(str(error))

    except Exception as error:
        st.error(
            "Không thể tải lịch sử trò chuyện trên Supabase."
        )
        st.caption(str(error))

    st.divider()

    if st.button("🗑 Xóa lịch sử trò chuyện trên Supabase"):

        try:
            delete_chat_messages_from_supabase()
            st.success("Đã xóa lịch sử trò chuyện.")
            st.rerun()

        except Exception as error:
            st.error("Không thể xóa lịch sử trò chuyện.")
            st.caption(str(error))


# =========================================================
# 12. LỊCH SỬ TÍNH TOÁN
# =========================================================

elif route == "history":

    st.markdown(
        '<div class="page-title">Lịch sử tính toán</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">Theo dõi và xem lại các kết quả tính toán đã lưu trên Supabase.</div>',
        unsafe_allow_html=True
    )

    try:
        records = load_calculations_from_supabase()

        if records:

            history_data = []

            for item in records:
                history_data.append({
                    "Thời gian": format_datetime(
                        item.get("created_at")
                    ),
                    "Tiền gốc": money(item.get("principal", 0)),
                    "Lãi suất có kỳ hạn": (
                        f'{safe_float(item.get("term_rate")):.2f}%/năm'
                    ),
                    "Lãi suất không kỳ hạn": (
                        f'{safe_float(item.get("non_term_rate")):.2f}%/năm'
                    ),
                    "Kỳ hạn": f'{item.get("months", 0)} tháng',
                    "Lãi có kỳ hạn": money(
                        item.get("term_interest", 0)
                    ),
                    "Tổng tiền": money(
                        item.get("term_total", 0)
                    )
                })

            history_df = pd.DataFrame(history_data)

            st.dataframe(
                history_df,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "↓ Tải lịch sử tính toán CSV",
                data=history_df.to_csv(
                    index=False
                ).encode("utf-8-sig"),
                file_name="NOVA_BANK_history.csv",
                mime="text/csv"
            )

            st.divider()

            if st.button("Xóa toàn bộ lịch sử tính toán"):

                try:
                    delete_calculations_from_supabase()
                    st.success(
                        "Đã xóa lịch sử tính toán trên Supabase."
                    )
                    st.rerun()

                except Exception as error:
                    st.error("Không thể xóa lịch sử.")
                    st.caption(str(error))

        else:
            st.info("Bạn chưa có lịch sử tính toán.")

    except Exception as error:
        st.error(
            "Không thể tải lịch sử tính toán từ Supabase."
        )
        st.caption(str(error))


# =========================================================
# 13. KIẾN THỨC TÀI CHÍNH
# =========================================================

elif route == "guide":

    st.markdown(
        '<div class="page-title">Kiến thức tài chính</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="page-subtitle">Những kiến thức cơ bản giúp bạn hiểu rõ hơn về tiền gửi tiết kiệm.</div>',
        unsafe_allow_html=True
    )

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

    st.latex(r"I=P\times\frac{r}{100}\times\frac{n}{12}")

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
        st.success("Tiền lãi dự kiến: 2.500.000 VNĐ.")

    st.info(
        "Thông tin mang tính chất học tập và tham khảo. "
        "Điều kiện tiền gửi thực tế tùy thuộc từng ngân hàng."
    )


# =========================================================
# 14. FOOTER
# =========================================================

st.html("""
<div class="nova-footer">
    <div class="footer-logo">
        NOVA<span style="color:#C5A46D;">.</span>
    </div>
    <div style="margin-top:10px;">DIGITAL BANKING EXPERIENCE</div>
    <div style="margin-top:10px;">
        © 2026 NOVA BANK · SMART SAVINGS CALCULATOR
    </div>
    <div style="margin-top:8px;">
        SIMPLICITY · TRANSPARENCY · SMART SAVINGS
    </div>
</div>
""")
