
import streamlit as st
import os
from google import genai
from google.genai import types


# ==================================================
# 1. CẤU HÌNH ỨNG DỤNG
# ==================================================

st.set_page_config(
    page_title="Tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="centered"
)

# Cấu hình Gemini
GEMINI_MODEL = "gemini-3.5-flash-lite"

st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")

st.write(
    "Công cụ hỗ trợ tính toán tiền lãi ngân hàng "
    "và chatbot AI tư vấn tiết kiệm."
)

st.divider()


# ==================================================
# 2. CÁC HÀM XỬ LÝ
# ==================================================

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

    return 0


def format_money(amount):
    """
    Định dạng số tiền theo VNĐ.
    """

    return f"{amount:,.0f} VNĐ"


def calculate_saving(
    principal,
    term_rate,
    non_term_rate,
    term_unit,
    non_term_unit,
    term_months
):
    """
    Tính tiền lãi và tổng tiền gửi tiết kiệm.
    Sử dụng phương pháp lãi đơn.
    """

    # Quy đổi lãi suất về năm
    annual_term_rate = convert_interest_rate(
        term_rate, term_unit
    )

    annual_non_term_rate = convert_interest_rate(
        non_term_rate, non_term_unit
    )

    # Chuyển từ % sang số thập phân
    annual_term_rate /= 100
    annual_non_term_rate /= 100

    # Quy đổi kỳ hạn
    years = term_months / 12
    days = term_months * 365 / 12

    # Tính lãi có kỳ hạn
    interest_term = (
        principal * annual_term_rate * years
    )

    # Tổng tiền khi đáo hạn
    total_term = principal + interest_term

    # Tính lãi không kỳ hạn
    interest_non_term = (
        principal * annual_non_term_rate * days / 365
    )

    # Tổng tiền theo lãi suất không kỳ hạn
    total_non_term = principal + interest_non_term

    return {
        "principal": principal,
        "term_rate": annual_term_rate * 100,
        "non_term_rate": annual_non_term_rate * 100,
        "term_months": term_months,
        "interest_term": interest_term,
        "total_term": total_term,
        "interest_non_term": interest_non_term,
        "total_non_term": total_non_term
    }


# ==================================================
# 3. KẾT NỐI GEMINI API
# ==================================================

def get_api_key():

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


# ==================================================
# 4. KHỞI TẠO SESSION STATE
# ==================================================

if "calculation_result" not in st.session_state:
    st.session_state.calculation_result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ==================================================
# 5. NHẬP THÔNG TIN TIỀN GỬI
# ==================================================

st.subheader("1. Thông tin tiền gửi")

principal = st.number_input(
    "Số tiền gửi ban đầu (VNĐ)",
    min_value=0,
    value=10000000,
    step=1000000,
    format="%d"
)


# ==================================================
# 6. NHẬP THÔNG TIN LÃI SUẤT
# ==================================================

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


# ==================================================
# 7. NHẬP KỲ HẠN GỬI
# ==================================================

st.subheader("3. Kỳ hạn gửi tiết kiệm")

term_months = st.selectbox(
    "Chọn kỳ hạn gửi",
    options=[1, 2, 3, 6, 9, 12, 18, 24, 36],
    format_func=lambda x: f"{x} tháng"
)


# ==================================================
# 8. NÚT TÍNH TOÁN
# ==================================================

if st.button(
    "🧮 TÍNH TIỀN GỬI TIẾT KIỆM",
    use_container_width=True
):

    if principal <= 0:

        st.session_state.calculation_result = None

        st.error(
            "Vui lòng nhập số tiền gửi lớn hơn 0."
        )

    else:

        result = calculate_saving(
            principal=principal,
            term_rate=term_rate,
            non_term_rate=non_term_rate,
            term_unit=term_unit,
            non_term_unit=non_term_unit,
            term_months=term_months
        )

        st.session_state.calculation_result = result

        st.success(
            "Đã tính toán tiền gửi tiết kiệm thành công!"
        )


# ==================================================
# 9. HIỂN THỊ KẾT QUẢ
# ==================================================

result = st.session_state.calculation_result

if result is not None:

    st.divider()

    st.subheader("4. KẾT QUẢ TÍNH TOÁN")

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

    st.subheader(
        "5. So sánh trường hợp áp dụng lãi suất không kỳ hạn"
    )

    col5, col6 = st.columns(2)

    with col5:

        st.metric(
            label="Tiền lãi không kỳ hạn",
            value=format_money(result["interest_non_term"])
        )

    with col6:

        st.metric(
            label="Tổng tiền theo lãi suất không kỳ hạn",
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
            "Tổng tiền theo lãi suất không kỳ hạn"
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
        "Lưu ý: Kết quả được tính theo phương pháp lãi đơn, "
        "quy ước 365 ngày/năm. Số tiền thực tế có thể khác "
        "tùy theo quy định của ngân hàng."
    )


# ==================================================
# 10. CHATBOT GEMINI AI
# ==================================================

st.divider()

st.header("🤖 CHATBOT TƯ VẤN TIẾT KIỆM")

st.write(
    "Xin chào! Tôi là trợ lý AI hỗ trợ giải đáp "
    "các câu hỏi về tiền gửi tiết kiệm ngân hàng."
)

api_key = get_api_key()

if not api_key:

    st.warning(
        "Chatbot chưa được kích hoạt. "
        "Vui lòng cấu hình GEMINI_API_KEY trong secrets.toml."
    )

else:

    try:

        client = create_gemini_client(api_key)

        # Hiển thị lịch sử trò chuyện
        for message in st.session_state.chat_history:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Nhận câu hỏi từ người dùng
        user_question = st.chat_input(
            "Nhập câu hỏi về tiết kiệm tại đây..."
        )

        if user_question:

            # Lưu câu hỏi
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_question
            })

            # Hiển thị câu hỏi
            with st.chat_message("user"):
                st.markdown(user_question)

            # Tạo dữ liệu ngữ cảnh từ kết quả tính toán
            if result is not None:

                calculation_context = f"""
                KẾT QUẢ TÍNH TOÁN TIỀN GỬI CỦA NGƯỜI DÙNG:

                Số tiền gốc: {format_money(result['principal'])}

                Lãi suất có kỳ hạn:
                {result['term_rate']}%/năm

                Lãi suất không kỳ hạn:
                {result['non_term_rate']}%/năm

                Kỳ hạn gửi:
                {result['term_months']} tháng

                Tiền lãi có kỳ hạn:
                {format_money(result['interest_term'])}

                Tổng tiền khi đáo hạn:
                {format_money(result['total_term'])}

                Tiền lãi không kỳ hạn:
                {format_money(result['interest_non_term'])}

                Tổng tiền theo lãi suất không kỳ hạn:
                {format_money(result['total_non_term'])}
                """

            else:

                calculation_context = """
                Người dùng chưa thực hiện phép tính tiền gửi.
                Hãy trả lời các câu hỏi kiến thức chung.
                Không tự giả định số tiền hoặc lãi suất.
                """

            # Hướng dẫn chatbot
            system_instruction = f"""
            Bạn là chatbot AI chuyên tư vấn kiến thức
            về tiền gửi tiết kiệm ngân hàng.

            NHIỆM VỤ:

            1. Giải thích cách tính lãi suất tiết kiệm.
            2. Giải thích tiền gửi có kỳ hạn và không kỳ hạn.
            3. Giải thích các loại kỳ hạn gửi tiết kiệm.
            4. Giải thích cách tính lãi khi rút trước hạn.
            5. Giải thích kết quả tính toán của ứng dụng.
            6. Hướng dẫn người dùng hiểu các khái niệm tài chính.
            7. Trả lời hoàn toàn bằng tiếng Việt.
            8. Trình bày câu trả lời ngắn gọn, dễ hiểu.

            QUY TẮC:

            - Không tự tạo thông tin về ngân hàng.
            - Không tự khẳng định lãi suất hiện hành.
            - Không cam kết lợi nhuận.
            - Không tự ý thay đổi kết quả tính toán.
            - Khi thực hiện phép tính, trình bày công thức.
            - Phân biệt rõ kết quả ước tính và thực tế.
            - Khuyến nghị kiểm tra điều khoản tại ngân hàng
              khi người dùng hỏi về quy định cụ thể.

            THÔNG TIN KHOẢN TIỀN GỬI:

            {calculation_context}
            """

            # Chuyển lịch sử thành định dạng Gemini
            conversation = []

            for message in st.session_state.chat_history:

                role = (
                    "user"
                    if message["role"] == "user"
                    else "model"
                )

                conversation.append({
                    "role": role,
                    "parts": [
                        {"text": message["content"]}
                    ]
                })

            # Gọi Gemini API
            with st.chat_message("assistant"):

                with st.spinner(
                    "🤖 Gemini đang suy nghĩ..."
                ):

                    try:

                        response = client.models.generate_content(
                            model=GEMINI_MODEL,
                            contents=conversation,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                temperature=0.7
                            )
                        )

                        answer = response.text

                        if not answer:

                            answer = (
                                "Xin lỗi, tôi chưa thể tạo câu trả lời. "
                                "Bạn vui lòng thử lại."
                            )

                        st.markdown(answer)

                        # Lưu câu trả lời
                        st.session_state.chat_history.append({
                            "role": "assistant",
                            "content": answer
                        })

                    except Exception as e:

                        st.error(
                            f"Không thể nhận phản hồi từ Gemini: {str(e)}"
                        )

    except Exception as e:

        st.error(
            f"Lỗi khởi tạo Gemini API: {str(e)}"
        )


# ==================================================
# 11. QUẢN LÝ LỊCH SỬ CHAT
# ==================================================

if st.session_state.chat_history:

    if st.button(
        "🗑️ XÓA LỊCH SỬ TRÒ CHUYỆN",
        use_container_width=True
    ):

        st.session_state.chat_history = []

        st.rerun()


# ==================================================
# 12. CHÂN TRANG
# ==================================================

st.divider()

st.caption(
    "Ứng dụng tính tiền gửi tiết kiệm tích hợp Gemini AI. "
    "Phục vụ mục đích học tập và tham khảo."
)
