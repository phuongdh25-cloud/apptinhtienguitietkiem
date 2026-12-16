
import streamlit as st

# ==============================
# CẤU HÌNH TRANG
# ==============================

st.set_page_config(
    page_title="Tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="centered"
)

st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")
st.write("Công cụ hỗ trợ tính toán tiền lãi và tổng tiền nhận được khi gửi tiết kiệm ngân hàng.")

st.divider()

# ==============================
# HÀM QUY ĐỔI LÃI SUẤT
# ==============================

def convert_interest_rate(rate, unit):
    """
    Quy đổi lãi suất về lãi suất năm.
    """
    if unit == "%/năm":
        return rate
    elif unit == "%/tháng":
        return rate * 12
    elif unit == "%/ngày":
        return rate * 365
    return 0


# ==============================
# HÀM ĐỊNH DẠNG TIỀN
# ==============================

def format_money(amount):
    return f"{amount:,.0f} VNĐ"


# ==============================
# NHẬP THÔNG TIN GỬI TIẾT KIỆM
# ==============================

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


# ==============================
# NHẬP KỲ HẠN GỬI
# ==============================

st.subheader("3. Kỳ hạn gửi tiết kiệm")

term_months = st.selectbox(
    "Chọn kỳ hạn gửi",
    options=[1, 2, 3, 6, 9, 12, 18, 24, 36],
    format_func=lambda x: f"{x} tháng"
)

# ==============================
# TÍNH TOÁN
# ==============================

if st.button("🧮 TÍNH TIỀN GỬI TIẾT KIỆM", use_container_width=True):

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

        # Thời gian gửi quy đổi ra năm
        years = term_months / 12

        # Số ngày quy đổi theo quy ước 365 ngày/năm
        days = term_months * 365 / 12

        # Tiền lãi có kỳ hạn
        interest_term = principal * annual_term_rate * years

        # Tổng tiền khi đáo hạn
        total_term = principal + interest_term

        # Tiền lãi nếu rút trước hạn
        interest_non_term = (
            principal * annual_non_term_rate * days / 365
        )

        # Tổng tiền nếu rút trước hạn
        total_non_term = principal + interest_non_term

        # ==============================
        # HIỂN THỊ KẾT QUẢ
        # ==============================

        st.divider()
        st.subheader("4. KẾT QUẢ TÍNH TOÁN")

        st.success("Tính toán thành công!")

        st.metric(
            label="Tổng tiền nhận được khi đáo hạn",
            value=format_money(total_term)
        )

        col3, col4 = st.columns(2)

        with col3:
            st.metric(
                label="Gốc ban đầu",
                value=format_money(principal)
            )

        with col4:
            st.metric(
                label="Tiền lãi có kỳ hạn",
                value=format_money(interest_term)
            )

        st.divider()

        st.subheader("5. So sánh trường hợp rút trước hạn")

        col5, col6 = st.columns(2)

        with col5:
            st.metric(
                label="Tiền lãi không kỳ hạn",
                value=format_money(interest_non_term)
            )

        with col6:
            st.metric(
                label="Tổng tiền khi rút trước hạn",
                value=format_money(total_non_term)
            )

        st.divider()

        # Bảng chi tiết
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
                format_money(principal),
                format_money(interest_term),
                format_money(total_term),
                format_money(interest_non_term),
                format_money(total_non_term)
            ]
        }

        st.table(result_data)

        st.caption(
            f"Kỳ hạn gửi: {term_months} tháng | "
            f"Lãi suất có kỳ hạn quy đổi: "
            f"{annual_term_rate * 100:.3f}%/năm | "
            f"Lãi suất không kỳ hạn quy đổi: "
            f"{annual_non_term_rate * 100:.3f}%/năm"
        )

        st.info(
            "Lưu ý: Kết quả là số liệu ước tính theo phương pháp "
            "lãi đơn, quy ước 365 ngày/năm. Chưa tính thuế, phí "
            "hoặc các quy định riêng của từng ngân hàng."
        )

