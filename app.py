
import streamlit as st
import os
from google import genai

# ==========================================
# 1. CẤU HÌNH TRANG
# ==========================================

st.set_page_config(
    page_title="Tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="centered"
)

GEMINI_MODEL = "gemini-3.5-flash-lite"

st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")
st.write(
    "Công cụ tính toán tiền lãi ngân hàng "
    "và chatbot AI hỗ trợ giải đáp thắc mắc."
)

st.divider()


# ==========================================
# 2. HÀM XỬ LÝ
# ==========================================

def convert_interest_rate(rate, unit):
    """Quy đổi lãi suất về lãi suất năm."""

    if unit == "%/năm":
        return rate
    elif unit == "%/tháng":
        return rate * 12
    elif unit == "%/ngày":
        return rate * 365

    return 0


def format_money(amount):
    return f"{amount:,.0f} VNĐ"


# ==========================================
# 3. KẾT NỐI GEMINI API
# ==========================================

def get_api_key():
    """Lấy API Key từ Streamlit Secrets hoặc biến môi trường."""

    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        api_key = ""

    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY", "")

    return api_key


@st.cache_resource
def create_gemini_client(api_key):
    return genai.Client(api_key=api_key)


# ==========================================
# 4. KHỞI TẠO SESSION STATE
# ==========================================

if "calculation_result" not in st.session_state:
    st.session_state.calculation_result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==========================================
# 5. NHẬP THÔNG TIN TIỀN GỬI
# ==========================================

st.subheader("1. Thông tin tiền gửi")

principal = st.number_input(
    "Số tiền gửi ban đầu (VNĐ)",
    min_value=0,
    value=10000000,
    step=1000000,
    format="%d"
)

st.subheader("2. Thông tin lãi suất")

col1, col2 = st.columns(2)

with col1:

    term_rate = st.number_input(
        "Lãi suất có kỳ hạn (%)",
        min_value=0.0,
        value=5.0,
        step=0.1
    )

    term_unit = st.selectbox(
        "Đơn vị lãi suất có kỳ hạn",
        ["%/năm", "%/tháng", "%/ngày"]
    )

with col2:

    non_term_rate = st.number_input(
        "Lãi suất không kỳ hạn (%)",
        min_value=0.0,
        value=0.1,
        step=0.1
    )

    non_term_unit = st.selectbox(
        "Đơn vị lãi suất không kỳ hạn",
        ["%/năm", "%/tháng", "%/ngày"]
    )


# ==========================================
# 6. NHẬP KỲ HẠN
# ==========================================

st.subheader("3. Kỳ hạn gửi tiết kiệm")

term_months = st.selectbox(
    "Chọn kỳ hạn gửi",
    options=[1, 2, 3, 6, 9, 12, 18, 24, 36],
    format_func=lambda x: f"{x} tháng"
)


# ==========================================
# 7. NÚT TÍNH TOÁN
# ==========================================

if st.button(
    "🧮 TÍNH TIỀN GỬI TIẾT KIỆM",
    use_container_width=True
):

    if principal <= 0:

        st.error("Vui lòng nhập số tiền gửi lớn hơn 0.")

    else:

        # Quy đổi lãi suất về năm
        annual_term_rate = convert_interest_rate(
            term_rate, term_unit
        )

        annual_non_term_rate = convert_interest_rate(
            non_term_rate, non_term_unit
        )

        # Chuyển lãi suất % sang số thập phân
        annual_term_rate /= 100
        annual_non_term_rate /= 100

        # Quy đổi thời gian
        years = term_months / 12
        days = term_months * 365 / 12

        # Tính lãi có kỳ hạn
        interest_term = (
            principal * annual_term_rate * years
        )

        # Tổng tiền đáo hạn
        total_term = principal + interest_term

        # Tính lãi không kỳ hạn
        interest_non_term = (
            principal * annual_non_term_rate * days / 365
        )

        # Tổng tiền nếu áp dụng lãi không kỳ hạn
        total_non_term = principal + interest_non_term

        # Lưu kết quả vào session state
        st.session_state.calculation_result = {
            "principal": principal,
            "term_rate": annual_term_rate * 100,
            "non_term_rate": annual_non_term_rate * 100,
            "term_months": term_months,
            "interest_term": interest_term,
            "total_term": total_term,
            "interest_non_term": interest_non_term,
            "total_non_term": total_non_term
        }


# ==========================================
# 8. HIỂN THỊ KẾT QUẢ
# ==========================================

result = st.session_state.calculation_result

if result is not None:

    st.divider()
    st.subheader("4. KẾT QUẢ TÍNH TOÁN")

    st.success("Tính toán thành công!")

    st.metric(
        label="Tổng tiền nhận được khi đáo hạn",
        value=format_money(result["total_term"])
    )

    col3, col4 = st.columns(2)

    with col3:

        st.metric(
            label="Gốc ban đầu",
            value=format_money(result["principal"])
        )

    with col4:

        st.metric(
            label="Tiền lãi có kỳ hạn",
            value=format_money(result["interest_term"])
        )

    st.divider()

    st.subheader("5. So sánh trường hợp rút trước hạn")

    col5, col6 = st.columns(2)

    with col5:

        st.metric(
            label="Tiền lãi không kỳ hạn",
            value=format_money(result["interest_non_term"])
        )

    with col6:

        st.metric(
            label="Tổng tiền khi rút trước hạn",
            value=format_money(result["total_non_term"])
        )

    st.divider()

    st.subheader("6. Bảng chi tiết khoản tiền gửi")

    result_data = {
        "Nội dung": [
            "Số tiền gốc ban đầu",
            "Tiền lãi có kỳ hạn",
            "Tổng tiền khi đáo hạn",
            "Tiền lãi không kỳ hạn",
            "Tổng tiền khi rút trước hạn"
        ],

        "Số tiền (VNĐ)": [
            format_money(result["principal"]),
            format_money(result["interest_term"]),
            format_money(result["total_term"]),
            format_money(result["interest_non_term"]),
            format_money(result["total_non_term"])
        ]
    }

    st.table(result_data)

    st.caption(
        f"Kỳ hạn gửi: {result['term_months']} tháng | "
        f"Lãi suất có kỳ hạn: {result['term_rate']:.3f}%/năm | "
        f"Lãi suất không kỳ hạn: {result['non_term_rate']:.3f}%/năm"
    )

    st.info(
        "Lưu ý: Kết quả là số liệu ước tính theo phương pháp "
        "lãi đơn, quy ước 365 ngày/năm. Chưa tính thuế, phí "
        "hoặc các quy định riêng của từng ngân hàng."
    )


# ==========================================
# 9. CHATBOT GEMINI AI
# ==========================================

st.divider()

st.header("🤖 CHATBOT TƯ VẤN TIẾT KIỆM")

st.write(
    "Bạn có thể đặt câu hỏi về lãi suất, kỳ hạn gửi, "
    "cách tính tiền lãi hoặc nhờ AI giải thích kết quả."
)

# Lấy API Key
api_key = get_api_key()

if not api_key:

    st.warning(
        "Chưa tìm thấy GEMINI_API_KEY. "
        "Vui lòng cấu hình API Key trước khi sử dụng chatbot."
    )

else:

    try:

        client = create_gemini_client(api_key)

        # Hiển thị lịch sử hội thoại
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Ô nhập câu hỏi
        user_question = st.chat_input(
            "Nhập câu hỏi của bạn tại đây..."
        )

        if user_question:

            # Hiển thị câu hỏi người dùng
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_question
            })

            with st.chat_message("user"):
                st.markdown(user_question)

            # Tạo ngữ cảnh kết quả tính toán
            if result is not None:

                calculation_context = f"""
                THÔNG TIN KHOẢN TIỀN GỬI CỦA NGƯỜI DÙNG:

                - Số tiền gốc: {format_money(result['principal'])}
                - Lãi suất có kỳ hạn: {result['term_rate']}%/năm
                - Lãi suất không kỳ hạn: {result['non_term_rate']}%/năm
                - Kỳ hạn gửi: {result['term_months']} tháng
                - Tiền lãi có kỳ hạn: {format_money(result['interest_term'])}
                - Tổng tiền đáo hạn: {format_money(result['total_term'])}
                - Tiền lãi không kỳ hạn: {format_money(result['interest_non_term'])}
                - Tổng tiền nếu áp dụng lãi không kỳ hạn: {format_money(result['total_non_term'])}
                """

            else:

                calculation_context = """
                Người dùng chưa thực hiện tính toán tiền gửi.
                Hãy trả lời các câu hỏi kiến thức chung về tiết kiệm.
                Không tự giả định số tiền hoặc lãi suất của người dùng.
                """

            # Hướng dẫn chatbot
            system_instruction = f"""
            Bạn là chatbot AI chuyên hỗ trợ kiến thức về
            tiền gửi tiết kiệm ngân hàng.

            NHIỆM VỤ:
            1. Giải thích cách tính lãi suất tiết kiệm.
            2. Giải thích tiền gửi có kỳ hạn và không kỳ hạn.
            3. Giải thích các hình thức gửi tiết kiệm.
            4. Giải đáp thắc mắc về rút tiền trước hạn.
            5. Hỗ trợ người dùng hiểu kết quả tính toán.
            6. Trả lời bằng tiếng Việt, thân thiện, dễ hiểu.
            7. Nếu có phép tính, trình bày công thức rõ ràng.

            QUY TẮC:
            - Không tự tạo ra thông tin về ngân hàng.
            - Không khẳng định lãi suất của một ngân hàng
              khi chưa có nguồn xác thực.
            - Phân biệt rõ thông tin ước tính và quy định thực tế.
            - Không tự ý thay đổi kết quả tính toán của ứng dụng.
            - Nếu thiếu dữ liệu, hãy yêu cầu người dùng cung cấp.
            - Không đưa ra cam kết lợi nhuận.
            - Nhắc người dùng kiểm tra điều khoản thực tế
              tại ngân hàng khi cần thiết.

            {calculation_context}
            """

            # Chuyển lịch sử hội thoại thành nội dung gửi Gemini
            conversation = []

            for message in st.session_state.chat_history[-12:]:

                role_name = (
                    "Người dùng"
                    if message["role"] == "user"
                    else "Trợ lý"
                )

                conversation.append(
                    f"{role_name}: {message['content']}"
                )

            prompt = (
                system_instruction
                + "\n\nLỊCH SỬ HỘI THOẠI:\n"
                + "\n".join(conversation)
                + "\n\nTrả lời câu hỏi cuối cùng của người dùng."
            )

            # Gọi Gemini API
            with st.chat_message("assistant"):

                with st.spinner("Gemini đang suy nghĩ..."):

                    try:

                        response = client.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=prompt
                        )

                        answer = response.text

                        if not answer:
                            answer = (
                                "Xin lỗi, chatbot chưa tạo được "
                                "câu trả lời. Bạn vui lòng thử lại."
                            )

                        st.markdown(answer)

                        # Lưu câu trả lời
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:

                        st.error(
                            f"Lỗi khi gọi Gemini API: {str(e)}"
                        )

    except Exception as e:

        st.error(
            f"Không thể kết nối Gemini: {str(e)}"
        )


# ==========================================
# 10. NÚT XÓA LỊCH SỬ CHAT
# ==========================================

if st.session_state.chat_history:

    if st.button("🗑️ Xóa lịch sử trò chuyện"):

        st.session_state.chat_history = []
        st.rerun()


# ==========================================
# 11. CHÂN TRANG
# ==========================================

st.divider()

st.caption(
    "Ứng dụng tính tiền gửi tiết kiệm tích hợp Gemini AI | "
    "Phục vụ mục đích học tập và tham khảo."
)
