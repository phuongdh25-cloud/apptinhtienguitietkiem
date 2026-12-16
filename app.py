import os
import streamlit as st
import pandas as pd
from google import genai
from google.genai import types


# ==========================================
# CẤU HÌNH TRANG
# ==========================================

st.set_page_config(
    page_title="Tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="centered"
)

GEMINI_MODEL = "gemini-3.5-flash-lite"


# ==========================================
# HÀM XỬ LÝ LÃI SUẤT
# ==========================================

def convert_interest_rate(rate, unit):
    """
    Quy đổi lãi suất về đơn vị %/năm.
    """
    if unit == "%/năm":
        return rate
    elif unit == "%/tháng":
        return rate * 12
    elif unit == "%/ngày":
        return rate * 365

    return rate


def calculate_interest(principal, annual_rate, months):
    """
    Tính lãi đơn theo số tháng gửi.
    """
    years = months / 12
    interest = principal * (annual_rate / 100) * years
    return interest


def format_money(amount):
    return f"{amount:,.0f} VNĐ"


# ==========================================
# GIAO DIỆN ỨNG DỤNG
# ==========================================

st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")

st.write(
    "Công cụ hỗ trợ tính toán tiền lãi và tổng tiền nhận "
    "được khi gửi tiết kiệm."
)


# ==========================================
# PHẦN 1: NHẬP THÔNG TIN
# ==========================================

st.header("1. Nhập thông tin tiền gửi")

with st.form("savings_form"):

    principal = st.number_input(
        "Số tiền gửi (VNĐ)",
        min_value=0,
        value=10000000,
        step=1000000,
        format="%d"
    )

    st.subheader("Lãi suất có kỳ hạn")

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

    st.subheader("Lãi suất không kỳ hạn")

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

    st.subheader("Thời gian gửi")

    term_months = st.selectbox(
        "Kỳ hạn gửi",
        [1, 2, 3, 6, 9, 12, 18, 24, 36],
        index=5,
        format_func=lambda x: f"{x} tháng"
    )

    submitted = st.form_submit_button(
        "TÍNH TIỀN GỬI",
        use_container_width=True
    )


# ==========================================
# PHẦN 2: TÍNH TOÁN
# ==========================================

if submitted:

    if principal <= 0:
        st.error("Vui lòng nhập số tiền gửi lớn hơn 0.")

    else:
        # Quy đổi lãi suất về %/năm
        annual_term_rate = convert_interest_rate(
            term_rate, term_unit
        )

        annual_non_term_rate = convert_interest_rate(
            non_term_rate, non_term_unit
        )

        # Tính lãi có kỳ hạn
        term_interest = calculate_interest(
            principal,
            annual_term_rate,
            term_months
        )

        term_total = principal + term_interest

        # Tính lãi không kỳ hạn để tham khảo
        non_term_interest = calculate_interest(
            principal,
            annual_non_term_rate,
            term_months
        )

        non_term_total = principal + non_term_interest

        # Lưu kết quả vào session
        st.session_state["calculation"] = {
            "principal": principal,
            "term_months": term_months,
            "term_rate": term_rate,
            "term_unit": term_unit,
            "non_term_rate": non_term_rate,
            "non_term_unit": non_term_unit,
            "term_interest": term_interest,
            "term_total": term_total,
            "non_term_interest": non_term_interest,
            "non_term_total": non_term_total
        }


# ==========================================
# PHẦN 3: HIỂN THỊ KẾT QUẢ
# ==========================================

if "calculation" in st.session_state:

    result = st.session_state["calculation"]

    st.divider()
    st.header("2. Kết quả tính toán")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            label="Gốc ban đầu",
            value=format_money(result["principal"])
        )

    with col2:
        st.metric(
            label="Tiền lãi có kỳ hạn",
            value=format_money(result["term_interest"])
        )

    st.success(
        f"**Tổng tiền nhận được:** "
        f"{format_money(result['term_total'])}"
    )

    st.subheader("So sánh hai hình thức gửi")

    comparison = pd.DataFrame({
        "Thông tin": [
            "Tiền gốc ban đầu",
            "Tiền lãi",
            "Tổng tiền nhận được"
        ],
        "Có kỳ hạn": [
            format_money(result["principal"]),
            format_money(result["term_interest"]),
            format_money(result["term_total"])
        ],
        "Không kỳ hạn (tham khảo)": [
            format_money(result["principal"]),
            format_money(result["non_term_interest"]),
            format_money(result["non_term_total"])
        ]
    })

    st.table(comparison)

    st.caption(
        "Lưu ý: Kết quả sử dụng phương pháp tính lãi đơn, "
        "quy đổi lãi suất theo năm và thời gian gửi theo tháng. "
        "Kết quả không thay thế cách tính thực tế của ngân hàng. "
        "Khi rút trước hạn, lãi suất áp dụng có thể khác."
    )


# ==========================================
# PHẦN 4: CHATBOT GOOGLE GEMINI
# ==========================================

st.divider()
st.header("3. Chatbot tư vấn tiết kiệm")
st.write(
    "Bạn có thể hỏi chatbot về cách tính lãi, "
    "lãi suất và các khái niệm tiết kiệm."
)


# Lấy API KEY từ Streamlit Secrets hoặc biến môi trường
def get_api_key():

    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        secret_key = ""

    return secret_key or os.getenv("GEMINI_API_KEY", "")


api_key = get_api_key()


# Khởi tạo lịch sử trò chuyện
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# Nút xóa hội thoại
if st.button("🗑️ Xóa lịch sử trò chuyện"):

    st.session_state.chat_history = []
    st.rerun()


if not api_key:

    st.warning(
        "Bạn chưa cấu hình API Key. "
        "Hãy thêm GEMINI_API_KEY vào Streamlit Secrets."
    )

else:

    # Hiển thị lịch sử trò chuyện
    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Ô nhập câu hỏi
    user_question = st.chat_input(
        "Nhập câu hỏi của bạn..."
    )

    if user_question:

        # Hiển thị câu hỏi
        st.session_state.chat_history.append({
            "role": "user",
            "content": user_question
        })

        with st.chat_message("user"):
            st.markdown(user_question)

        # Lấy kết quả tính toán gần nhất
        if "calculation" in st.session_state:

            result = st.session_state["calculation"]

            calculation_context = f"""
            Thông tin tính toán gần nhất:
            - Số tiền gốc: {format_money(result['principal'])}
            - Kỳ hạn: {result['term_months']} tháng
            - Lãi có kỳ hạn: {format_money(result['term_interest'])}
            - Tổng tiền có kỳ hạn: {format_money(result['term_total'])}
            - Lãi không kỳ hạn tham khảo:
              {format_money(result['non_term_interest'])}
            """

        else:

            calculation_context = (
                "Người dùng chưa thực hiện phép tính nào."
            )

        system_instruction = f"""
        Bạn là chatbot hỗ trợ giải thích kiến thức về
        tiền gửi tiết kiệm và cách tính lãi.

        Yêu cầu:
        1. Trả lời bằng tiếng Việt.
        2. Giải thích rõ ràng, dễ hiểu.
        3. Có thể hướng dẫn công thức tính lãi đơn.
        4. Khi phù hợp, sử dụng thông tin tính toán gần nhất.
        5. Không tự bịa ra lãi suất hoặc chính sách ngân hàng.
        6. Nếu thiếu dữ liệu, hãy nói rõ.
        7. Không khẳng định kết quả là cam kết của ngân hàng.

        {calculation_context}
        """

        try:

            with st.chat_message("assistant"):

                with st.spinner("Gemini đang trả lời..."):

                    client = genai.Client(
                        api_key=api_key
                    )

                    # Chuyển lịch sử thành nội dung gửi đến Gemini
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
                            temperature=0.7
                        )
                    )

                    answer = response.text

                    if not answer:
                        answer = "Gemini chưa tạo được câu trả lời. Bạn hãy thử lại."

                    st.markdown(answer)

            # Lưu câu trả lời
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:

            st.error(
                "Không thể kết nối Gemini. "
                "Vui lòng kiểm tra API Key, model hoặc hạn mức API."
            )

            st.caption(f"Thông tin lỗi: {e}")


# ==========================================
# CHÂN TRANG
# ==========================================

st.divider()

st.caption(
    "Ứng dụng tính tiền gửi tiết kiệm | "
    "Tích hợp Google Gemini API"
)
