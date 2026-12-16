
import streamlit as st
import os
from google import genai

# =====================================================
# 1. CẤU HÌNH ỨNG DỤNG
# =====================================================

st.set_page_config(
    page_title="Tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="centered"
)

GEMINI_MODEL = "gemini-3.8-flash-lite"

st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")

st.write(
    "Công cụ hỗ trợ tính toán tiền lãi, tổng tiền nhận được "
    "và tư vấn tài chính bằng trí tuệ nhân tạo Gemini."
)

st.divider()


# =====================================================
# 2. KHỞI TẠO SESSION STATE
# =====================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "calculation" not in st.session_state:
    st.session_state.calculation = None


# =====================================================
# 3. HÀM QUY ĐỔI LÃI SUẤT
# =====================================================

def convert_interest_rate(rate, unit):

    if unit == "%/năm":
        return rate

    elif unit == "%/tháng":
        return rate * 12

    elif unit == "%/ngày":
        return rate * 365

    return 0


# =====================================================
# 4. HÀM ĐỊNH DẠNG TIỀN
# =====================================================

def format_money(amount):
    return f"{amount:,.0f} VNĐ"


# =====================================================
# 5. NHẬP THÔNG TIN GỬI TIẾT KIỆM
# =====================================================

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


# =====================================================
# 6. NHẬP KỲ HẠN GỬI
# =====================================================

st.subheader("3. Kỳ hạn gửi tiết kiệm")

term_months = st.selectbox(
    "Chọn kỳ hạn gửi",
    options=[1, 2, 3, 6, 9, 12, 18, 24, 36],
    format_func=lambda x: f"{x} tháng"
)


# =====================================================
# 7. TÍNH TOÁN TIỀN GỬI
# =====================================================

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

        # Quy đổi thời gian gửi
        years = term_months / 12
        days = term_months * 365 / 12

        # Tính tiền lãi có kỳ hạn
        interest_term = (
            principal * annual_term_rate * years
        )

        # Tổng tiền khi đáo hạn
        total_term = principal + interest_term

        # Tính tiền lãi không kỳ hạn
        interest_non_term = (
            principal * annual_non_term_rate * days / 365
        )

        # Tổng tiền khi rút trước hạn
        total_non_term = principal + interest_non_term

        # Lưu kết quả vào session state
        st.session_state.calculation = {
            "principal": principal,
            "term_rate": annual_term_rate * 100,
            "non_term_rate": annual_non_term_rate * 100,
            "term_months": term_months,
            "interest_term": interest_term,
            "total_term": total_term,
            "interest_non_term": interest_non_term,
            "total_non_term": total_non_term
        }


# =====================================================
# 8. HIỂN THỊ KẾT QUẢ
# =====================================================

if st.session_state.calculation is not None:

    result = st.session_state.calculation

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
        f"Lãi suất không kỳ hạn: "
        f"{result['non_term_rate']:.3f}%/năm"
    )

    st.info(
        "Kết quả được tính theo phương pháp lãi đơn, "
        "quy ước 365 ngày/năm. Số liệu mang tính tham khảo."
    )


# =====================================================
# 9. KHỞI TẠO GEMINI API
# =====================================================

def get_gemini_client():

    # Lấy API Key từ Streamlit Secrets hoặc biến môi trường
    api_key = st.secrets.get(
        "GEMINI_API_KEY",
        os.getenv("GEMINI_API_KEY", "")
    )

    if not api_key:
        return None

    return genai.Client(api_key=api_key)


# =====================================================
# 10. TẠO NGỮ CẢNH CHO CHATBOT
# =====================================================

def create_context():

    context = """
    Bạn là chatbot AI tư vấn về tiền gửi tiết kiệm ngân hàng.

    Nhiệm vụ:
    1. Giải thích cách tính tiền gửi tiết kiệm.
    2. Giải thích lãi suất có kỳ hạn và không kỳ hạn.
    3. Giải thích các kết quả tính toán.
    4. Hướng dẫn người dùng hiểu về tiền gốc và tiền lãi.
    5. Trả lời các câu hỏi liên quan đến tiết kiệm ngân hàng.

    Quy tắc:
    - Trả lời bằng tiếng Việt.
    - Trình bày dễ hiểu, rõ ràng và thân thiện.
    - Khi tính toán, cần trình bày công thức và kết quả.
    - Không tự tạo ra lãi suất hoặc chính sách ngân hàng.
    - Nếu thiếu dữ liệu, hãy yêu cầu người dùng cung cấp.
    - Phân biệt rõ thông tin tham khảo và chính sách thực tế.
    - Không khẳng định kết quả là cam kết của ngân hàng.
    """

    # Cung cấp thông tin tính toán cho chatbot
    result = st.session_state.calculation

    if result is not None:

        context += f"""

        THÔNG TIN KHOẢN TIỀN GỬI HIỆN TẠI:

        - Số tiền gốc: {result['principal']:,.0f} VNĐ
        - Lãi suất có kỳ hạn: {result['term_rate']}%/năm
        - Lãi suất không kỳ hạn: {result['non_term_rate']}%/năm
        - Kỳ hạn gửi: {result['term_months']} tháng
        - Tiền lãi có kỳ hạn: {result['interest_term']:,.0f} VNĐ
        - Tổng tiền khi đáo hạn: {result['total_term']:,.0f} VNĐ
        - Tiền lãi không kỳ hạn: {result['interest_non_term']:,.0f} VNĐ
        - Tổng tiền khi rút trước hạn: {result['total_non_term']:,.0f} VNĐ

        Hãy sử dụng những dữ liệu này để trả lời
        nếu người dùng hỏi về khoản tiền gửi hiện tại.
        """

    return context


# =====================================================
# 11. GIAO DIỆN CHATBOT GEMINI
# =====================================================

st.divider()

st.title("🤖 CHATBOT TƯ VẤN TIẾT KIỆM")

st.write(
    "Bạn có thể trò chuyện với Gemini để tìm hiểu "
    "về lãi suất, tiền gửi và kết quả tính toán."
)

# Hiển thị lời chào
if not st.session_state.messages:

    with st.chat_message("assistant"):

        st.markdown(
            """
            Xin chào! Tôi là chatbot AI tư vấn tiền gửi tiết kiệm.

            Tôi có thể giúp bạn:

            - Giải thích cách tính lãi suất ngân hàng.
            - Phân biệt lãi suất có kỳ hạn và không kỳ hạn.
            - Giải thích kết quả tính tiền gửi.
            - Giải đáp các câu hỏi về tiết kiệm.

            Bạn muốn tìm hiểu điều gì?
            """
        )


# Hiển thị lịch sử trò chuyện
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# Ô nhập câu hỏi
user_prompt = st.chat_input(
    "Nhập câu hỏi của bạn tại đây..."
)


# =====================================================
# 12. XỬ LÝ CÂU HỎI VÀ GỌI GEMINI API
# =====================================================

if user_prompt:

    # Hiển thị câu hỏi của người dùng
    st.session_state.messages.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):

        with st.spinner("Gemini đang suy nghĩ..."):

            try:

                client = get_gemini_client()

                if client is None:

                    answer = (
                        "⚠️ Chưa tìm thấy Gemini API Key. "
                        "Vui lòng cấu hình GEMINI_API_KEY "
                        "trong Streamlit Secrets hoặc biến môi trường."
                    )

                else:

                    # Tạo nội dung hội thoại
                    conversation = create_context()

                    conversation += "\n\nLỊCH SỬ HỘI THOẠI:\n"

                    for message in st.session_state.messages:

                        if message["role"] == "user":
                            conversation += (
                                "\nNgười dùng: "
                                + message["content"]
                            )

                        else:
                            conversation += (
                                "\nTrợ lý: "
                                + message["content"]
                            )

                    conversation += "\n\nTrợ lý hãy trả lời câu hỏi mới nhất của người dùng."

                    # Gọi Gemini API
                    response = client.models.generate_content(
                        model=GEMINI_MODEL,
                        contents=conversation
                    )

                    answer = response.text

                    if not answer:
                        answer = "Gemini chưa tạo được câu trả lời. Vui lòng thử lại."

            except Exception as e:

                answer = (
                    "❌ Đã xảy ra lỗi khi kết nối Gemini API.\n\n"
                    "Chi tiết lỗi: " + str(e)
                )

        st.markdown(answer)

    # Lưu câu trả lời vào lịch sử
    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })


# =====================================================
# 13. NÚT XÓA LỊCH SỬ CHAT
# =====================================================

if st.session_state.messages:

    if st.button("🗑️ Xóa lịch sử trò chuyện"):

        st.session_state.messages = []

        st.rerun()


# =====================================================
# 14. THÔNG TIN CUỐI TRANG
# =====================================================

st.divider()

st.caption(
    "Ứng dụng tính tiền gửi tiết kiệm kết hợp Gemini AI. "
    "Thông tin chỉ mang tính chất tham khảo, "
    "không thay thế tư vấn chính thức từ ngân hàng."
)
