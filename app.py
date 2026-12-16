
import os
import streamlit as st
from google import genai
from google.genai import types


# =====================================================
# 1. CẤU HÌNH TRANG
# =====================================================

st.set_page_config(
    page_title="Tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="wide"
)

GEMINI_MODEL = "gemini-3.8-flash-lite"


# =====================================================
# 2. LẤY GEMINI API KEY
# =====================================================

def get_api_key():
    """Lấy API Key từ Streamlit Secrets hoặc Environment."""

    try:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        api_key = ""

    if not api_key:
        api_key = os.getenv("GEMINI_API_KEY", "")

    return api_key


# =====================================================
# 3. KẾT NỐI GEMINI
# =====================================================

@st.cache_resource
def get_gemini_client(api_key):
    return genai.Client(api_key=api_key)


# =====================================================
# 4. KHỞI TẠO CHATBOT
# =====================================================

SYSTEM_INSTRUCTION = """
Bạn là trợ lý AI chuyên hỗ trợ người dùng tìm hiểu về
tiền gửi tiết kiệm ngân hàng.

Nhiệm vụ:
1. Giải thích các khái niệm về tiền gửi tiết kiệm.
2. Giải thích lãi suất có kỳ hạn và không kỳ hạn.
3. Hướng dẫn cách tính tiền lãi và tổng tiền nhận được.
4. Phân tích và so sánh các kỳ hạn gửi.
5. Giải thích trường hợp rút tiền trước hạn.
6. Hỗ trợ người dùng hiểu kết quả từ ứng dụng tính toán.

Nguyên tắc trả lời:
- Sử dụng tiếng Việt.
- Trả lời dễ hiểu, rõ ràng, có ví dụ khi cần thiết.
- Ưu tiên sử dụng dữ liệu khoản tiền gửi được cung cấp.
- Không tự ý thay đổi dữ liệu tính toán.
- Nếu thiếu thông tin, hãy hỏi lại người dùng.
- Không tự nhận là nhân viên hoặc đại diện ngân hàng.
- Không tự tạo ra lãi suất hoặc chính sách ngân hàng.
- Phân biệt rõ kết quả ước tính và kết quả thực tế.
- Không cam kết lợi nhuận hoặc đưa ra khuyến nghị đầu tư
  mang tính bảo đảm.
"""


def create_chat(client):
    return client.chats.create(
        model=GEMINI_MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.5,
            max_output_tokens=2048
        )
    )


# =====================================================
# 5. HÀM QUY ĐỔI LÃI SUẤT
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
# 6. HÀM ĐỊNH DẠNG TIỀN
# =====================================================

def format_money(amount):
    return f"{amount:,.0f} VNĐ"


# =====================================================
# 7. HÀM TÍNH TIỀN GỬI
# =====================================================

def calculate_savings(
    principal,
    term_rate,
    term_unit,
    non_term_rate,
    non_term_unit,
    term_months
):

    annual_term_rate = convert_interest_rate(
        term_rate, term_unit
    ) / 100

    annual_non_term_rate = convert_interest_rate(
        non_term_rate, non_term_unit
    ) / 100

    years = term_months / 12

    days = term_months * 365 / 12

    # Tiền lãi có kỳ hạn
    interest_term = (
        principal * annual_term_rate * years
    )

    # Tổng tiền khi đáo hạn
    total_term = principal + interest_term

    # Tiền lãi không kỳ hạn
    interest_non_term = (
        principal * annual_non_term_rate * days / 365
    )

    # Tổng tiền nếu rút trước hạn
    total_non_term = principal + interest_non_term

    return {
        "principal": principal,
        "interest_term": interest_term,
        "total_term": total_term,
        "interest_non_term": interest_non_term,
        "total_non_term": total_non_term,
        "annual_term_rate": annual_term_rate * 100,
        "annual_non_term_rate": annual_non_term_rate * 100,
        "term_months": term_months
    }


# =====================================================
# 8. TIÊU ĐỀ ỨNG DỤNG
# =====================================================

st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")

st.write(
    "Ứng dụng hỗ trợ tính toán tiền lãi, "
    "tổng tiền nhận được và tư vấn thông tin "
    "tiền gửi tiết kiệm bằng trí tuệ nhân tạo Gemini."
)

st.divider()


# =====================================================
# 9. THANH BÊN
# =====================================================

with st.sidebar:

    st.title("🏦 SAVINGS APP")

    st.write("Ứng dụng tính tiền gửi tiết kiệm")

    st.divider()

    st.subheader("🤖 Trợ lý AI")

    st.write("Mô hình AI đang sử dụng:")

    st.code(GEMINI_MODEL)

    st.caption(
        "Chatbot được tích hợp bằng Gemini API."
    )

    st.divider()

    st.caption("Phiên bản ứng dụng: 1.0")


# =====================================================
# 10. NHẬP THÔNG TIN TIỀN GỬI
# =====================================================

st.header("1. Thông tin tiền gửi")

principal = st.number_input(
    "Số tiền gửi ban đầu (VNĐ)",
    min_value=0,
    value=10000000,
    step=1000000,
    format="%d"
)


# =====================================================
# 11. NHẬP THÔNG TIN LÃI SUẤT
# =====================================================

st.header("2. Thông tin lãi suất")

col1, col2 = st.columns(2)

with col1:

    st.subheader("Lãi suất có kỳ hạn")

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

    st.subheader("Lãi suất không kỳ hạn")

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
# 12. NHẬP KỲ HẠN
# =====================================================

st.header("3. Kỳ hạn gửi tiết kiệm")

term_months = st.selectbox(
    "Chọn kỳ hạn gửi",
    options=[1, 2, 3, 6, 9, 12, 18, 24, 36],
    format_func=lambda x: f"{x} tháng"
)


# =====================================================
# 13. NÚT TÍNH TOÁN
# =====================================================

if st.button(
    "🧮 TÍNH TIỀN GỬI TIẾT KIỆM",
    use_container_width=True
):

    if principal <= 0:

        st.error(
            "Vui lòng nhập số tiền gửi lớn hơn 0."
        )

    else:

        result = calculate_savings(
            principal,
            term_rate,
            term_unit,
            non_term_rate,
            non_term_unit,
            term_months
        )

        # Lưu kết quả vào session
        st.session_state["calculation"] = result

        st.success("Tính toán thành công!")


# =====================================================
# 14. HIỂN THỊ KẾT QUẢ
# =====================================================

if "calculation" in st.session_state:

    result = st.session_state["calculation"]

    st.divider()

    st.header("4. KẾT QUẢ TÍNH TOÁN")

    col3, col4 = st.columns(2)

    with col3:

        st.metric(
            label="💰 Gốc ban đầu",
            value=format_money(
                result["principal"]
            )
        )

    with col4:

        st.metric(
            label="💵 Tiền lãi có kỳ hạn",
            value=format_money(
                result["interest_term"]
            )
        )

    st.metric(
        label="🏆 TỔNG TIỀN NHẬN ĐƯỢC KHI ĐÁO HẠN",
        value=format_money(
            result["total_term"]
        )
    )

    st.divider()

    # So sánh rút trước hạn

    st.subheader(
        "5. So sánh trường hợp rút trước hạn"
    )

    col5, col6 = st.columns(2)

    with col5:

        st.metric(
            label="Tiền lãi không kỳ hạn",
            value=format_money(
                result["interest_non_term"]
            )
        )

    with col6:

        st.metric(
            label="Tổng tiền khi rút trước hạn",
            value=format_money(
                result["total_non_term"]
            )
        )

    st.divider()

    # Bảng kết quả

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
        f"Kỳ hạn: {result['term_months']} tháng | "
        f"Lãi suất có kỳ hạn quy đổi: "
        f"{result['annual_term_rate']:.3f}%/năm | "
        f"Lãi suất không kỳ hạn quy đổi: "
        f"{result['annual_non_term_rate']:.3f}%/năm"
    )

    st.info(
        "Kết quả là số liệu ước tính theo phương pháp lãi đơn, "
        "quy ước 365 ngày/năm. Số tiền thực tế có thể khác "
        "theo quy định của ngân hàng và số ngày gửi thực tế."
    )


# =====================================================
# 15. CHATBOT GEMINI AI
# =====================================================

st.divider()

st.header("🤖 7. CHATBOT TƯ VẤN TIỀN GỬI TIẾT KIỆM")

st.write(
    "Bạn có thể đặt câu hỏi về lãi suất, kỳ hạn, "
    "cách tính tiền lãi hoặc nhờ AI giải thích "
    "kết quả tính toán."
)

# Lấy API Key

api_key = get_api_key()


if not api_key:

    st.warning(
        "Chưa tìm thấy Gemini API Key. "
        "Vui lòng cấu hình API Key trước khi sử dụng chatbot."
    )

    st.code(
        'GEMINI_API_KEY = "YOUR_API_KEY"',
        language="toml"
    )

else:

    try:

        client = get_gemini_client(api_key)

        # Khởi tạo lịch sử hội thoại
        if "messages" not in st.session_state:
            st.session_state.messages = []

        # Khởi tạo phiên chat Gemini
        if "gemini_chat" not in st.session_state:
            st.session_state.gemini_chat = create_chat(
                client
            )

        # Nút xóa lịch sử
        col_chat1, col_chat2 = st.columns([4, 1])

        with col_chat2:

            if st.button(
                "🗑️ Xóa chat",
                use_container_width=True
            ):

                st.session_state.messages = []

                st.session_state.gemini_chat = create_chat(
                    client
                )

                st.rerun()

        # Hiển thị lịch sử trò chuyện
        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        # Ô nhập câu hỏi
        user_question = st.chat_input(
            "Nhập câu hỏi của bạn tại đây..."
        )

        if user_question:

            # Hiển thị câu hỏi người dùng
            with st.chat_message("user"):

                st.markdown(user_question)

            st.session_state.messages.append(
                {
                    "role": "user",
                    "content": user_question
                }
            )

            # Lấy thông tin kết quả tính toán
            calculation = st.session_state.get(
                "calculation"
            )

            if calculation:

                context = f"""
                THÔNG TIN KHOẢN TIỀN GỬI HIỆN TẠI:

                - Gốc ban đầu: {calculation['principal']:,.0f} VNĐ
                - Kỳ hạn: {calculation['term_months']} tháng
                - Lãi suất có kỳ hạn:
                  {calculation['annual_term_rate']:.3f}%/năm
                - Lãi suất không kỳ hạn:
                  {calculation['annual_non_term_rate']:.3f}%/năm
                - Tiền lãi có kỳ hạn:
                  {calculation['interest_term']:,.0f} VNĐ
                - Tổng tiền khi đáo hạn:
                  {calculation['total_term']:,.0f} VNĐ
                - Tiền lãi không kỳ hạn:
                  {calculation['interest_non_term']:,.0f} VNĐ
                - Tổng tiền khi rút trước hạn:
                  {calculation['total_non_term']:,.0f} VNĐ

                Hãy sử dụng thông tin này để hỗ trợ trả lời
                câu hỏi nếu có liên quan.
                """

            else:

                context = """
                Người dùng chưa thực hiện tính toán khoản
                tiền gửi nào. Hãy trả lời câu hỏi dựa trên
                kiến thức chung và không tự giả định dữ liệu.
                """

            # Gửi câu hỏi tới Gemini
            with st.chat_message("assistant"):

                with st.spinner(
                    "Gemini đang suy nghĩ..."
                ):

                    try:

                        full_prompt = f"""
                        {context}

                        CÂU HỎI CỦA NGƯỜI DÙNG:
                        {user_question}
                        """

                        response = (
                            st.session_state.gemini_chat
                            .send_message(full_prompt)
                        )

                        answer = response.text

                        if not answer:
                            answer = (
                                "Xin lỗi, Gemini chưa tạo được "
                                "câu trả lời. Vui lòng thử lại."
                            )

                        st.markdown(answer)

                        st.session_state.messages.append(
                            {
                                "role": "assistant",
                                "content": answer
                            }
                        )

                    except Exception as e:

                        st.error(
                            f"Không thể nhận phản hồi từ Gemini: {e}"
                        )

    except Exception as e:

        st.error(
            f"Lỗi kết nối Gemini API: {e}"
        )


# =====================================================
# 16. CHÂN TRANG
# =====================================================

st.divider()

st.caption(
    "© 2026 - Ứng dụng tính tiền gửi tiết kiệm "
    "| Powered by Streamlit & Google Gemini AI"
)
