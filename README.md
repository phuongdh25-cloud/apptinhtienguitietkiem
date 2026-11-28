# apptinhtienguitietkiem

import streamlit as st

# ==============================
# CẤU HÌNH TRANG
# ==============================
st.set_page_config(
    page_title="Ứng dụng tính tiền gửi tiết kiệm",
    page_icon="🏦",
    layout="centered"
)

# ==============================
# TIÊU ĐỀ
# ==============================
st.title("🏦 ỨNG DỤNG TÍNH TIỀN GỬI TIẾT KIỆM")
st.write("Công cụ hỗ trợ tính toán tiền lãi và tổng số tiền nhận được khi gửi tiết kiệm ngân hàng.")

st.divider()

# ==============================
# NHẬP THÔNG TIN
# ==============================
st.subheader("📝 Thông tin tiền gửi")

tien_gui = st.number_input(
    "Nhập số tiền gửi ban đầu (VNĐ)",
    min_value=0,
    value=10000000,
    step=1000000,
    format="%d"
)

lai_suat = st.number_input(
    "Lãi suất ngân hàng (%/năm)",
    min_value=0.0,
    max_value=100.0,
    value=5.0,
    step=0.1
)

ky_han = st.selectbox(
    "Chọn kỳ hạn gửi tiết kiệm",
    options=[1, 3, 6, 9, 12, 18, 24, 36],
    format_func=lambda x: f"{x} tháng"
)

phuong_thuc = st.radio(
    "Phương thức nhận lãi",
    ["Nhận lãi cuối kỳ", "Nhận lãi hàng tháng"]
)

# ==============================
# TÍNH TOÁN
# ==============================
if st.button("TÍNH TIỀN GỬI TIẾT KIỆM", use_container_width=True):

    if tien_gui <= 0:
        st.error("Vui lòng nhập số tiền gửi lớn hơn 0!")

    else:
        # Số tiền gốc ban đầu
        tien_goc = tien_gui

        # Thời gian gửi tính theo năm
        thoi_gian = ky_han / 12

        # Công thức tính lãi đơn
        tien_lai = tien_goc * (lai_suat / 100) * thoi_gian

        # Tổng số tiền nhận cuối kỳ
        tong_tien = tien_goc + tien_lai

        # Lãi nhận hàng tháng
        lai_hang_thang = tien_goc * (lai_suat / 100) / 12

        st.divider()
        st.subheader("📊 KẾT QUẢ TÍNH TOÁN")

        # Hiển thị tổng tiền
        st.success("Kết quả tính tiền gửi tiết kiệm")

        st.metric(
            label="Tổng số tiền nhận được",
            value=f"{tong_tien:,.0f} VNĐ"
        )

        # Hiển thị chi tiết
        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                label="Gốc ban đầu",
                value=f"{tien_goc:,.0f} VNĐ"
            )

        with col2:
            st.metric(
                label="Tiền lãi",
                value=f"{tien_lai:,.0f} VNĐ"
            )

        st.divider()

        st.write("### Chi tiết khoản tiết kiệm")

        st.write(f"**Số tiền gửi:** {tien_goc:,.0f} VNĐ")
        st.write(f"**Lãi suất:** {lai_suat:.2f}%/năm")
        st.write(f"**Kỳ hạn:** {ky_han} tháng")
        st.write(f"**Phương thức nhận lãi:** {phuong_thuc}")

        if phuong_thuc == "Nhận lãi cuối kỳ":
            st.info(
                f"Tổng tiền nhận khi đáo hạn: {tong_tien:,.0f} VNĐ"
            )
        else:
            st.info(
                f"Tiền lãi nhận mỗi tháng: {lai_hang_thang:,.0f} VNĐ\n\n"
                f"Tổng tiền lãi trong {ky_han} tháng: {tien_lai:,.0f} VNĐ\n\n"
                f"Tiền gốc nhận khi đáo hạn: {tien_goc:,.0f} VNĐ"
            )

        st.caption(
            "Lưu ý: Đây là kết quả ước tính theo phương pháp lãi đơn, "
            "chưa tính thuế, phí hoặc các quy định riêng của ngân hàng."
        )

