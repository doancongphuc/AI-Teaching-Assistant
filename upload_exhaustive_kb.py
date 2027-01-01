import sys
from supabase import create_client, Client

# Tối ưu hiển thị Tiếng Việt trên Windows Terminal
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# 1. THÔNG SỐ KẾT NỐI SUPABASE
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 2. DỮ LIỆU TRI THỨC BỔ SUNG VÉT CẠN (MYSQL & JAVA)
exhaustive_chunks = [
    # ==================== MÔN MYSQL (MYSQL_TC) ====================
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 2,
        "section_title": "Cách xử lý đụng độ Cổng (Port 3306) trong XAMPP MySQL",
        "topic_type": "error_case",
        "content": "Lỗi MySQL không khởi động được trong XAMPP (Control Panel báo đỏ): Thường do cổng 3306 bị chiếm dụng bởi phần mềm khác (VMware, Skype). Cách khắc phục: 1. Mở XAMPP -> Config -> my.ini; 2. Tìm dòng 'port=3306' đổi thành 'port=3307'; 3. Lưu file và khởi động lại dịch vụ MySQL.",
        "metadata": {"source": "Xue_ly_Loi_XAMPP_2026", "difficulty": "basic"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 3,
        "section_title": "Cú pháp thiết lập Khóa ngoại (FOREIGN KEY) có ON DELETE CASCADE",
        "topic_type": "sql_syntax",
        "content": "Cú pháp tạo ràng buộc khóa ngoại tự động xóa dữ liệu liên quan: ALTER TABLE tb_sinhvien ADD CONSTRAINT fk_sinhvien_khoa FOREIGN KEY (makhoa) REFERENCES tb_khoa(makhoa) ON DELETE CASCADE ON UPDATE CASCADE; Ý nghĩa: Khi một khoa bị xóa ở bảng tb_khoa, toàn bộ sinh viên thuộc khoa đó ở tb_sinhvien sẽ tự động bị xóa theo.",
        "metadata": {"source": "GT_MySQL_K49TC_Chapter3", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 3,
        "section_title": "Kỹ thuật LEFT JOIN để tìm kiếm bản ghi không có dữ liệu liên kết",
        "topic_type": "sql_syntax",
        "content": "Sử dụng LEFT JOIN kết hợp với WHERE ... IS NULL để tìm các đối tượng ở bảng cha chưa có dữ liệu ở bảng con. Ví dụ tìm sinh viên chưa thi môn nào: SELECT sv.masv, sv.tensv FROM tb_sinhvien sv LEFT JOIN tb_ketqua kq ON sv.masv = kq.masv WHERE kq.masv IS NULL;",
        "metadata": {"source": "GT_MySQL_K49TC_Chapter3", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 4,
        "section_title": "Chẩn đoán Lỗi Error 1052: Column in field list is ambiguous",
        "topic_type": "error_case",
        "content": "Lỗi 1052 xuất hiện khi thực hiện câu lệnh JOIN giữa các bảng có cùng tên cột (ví dụ cả 2 bảng đều có cột masv) nhưng ở từ khóa SELECT hoặc WHERE lại không chỉ định rõ cột đó thuộc bảng nào. Cách khắc phục: Sử dụng Alias (bí danh) chỉ định rõ ràng tên bảng, ví dụ dùng sv.masv hoặc kq.masv thay vì gõ masv chung chung.",
        "metadata": {"source": "MySQL_Error_KB_2026", "difficulty": "intermediate"}
    },

    # ==================== MÔN JAVA (JAVA_CD) ====================
    {
        "course_code": "JAVA_CD",
        "chapter_id": 2,
        "section_title": "Giải quyết triệt để lỗi trôi lệnh Scanner trong Java",
        "topic_type": "error_case",
        "content": "Nguyên nhân trôi lệnh nextLine(): Khi nhập số bằng nextInt() hoặc nextDouble(), ký tự xuống dòng '\\n' (khi bấm Enter) vẫn còn lưu lại trong bộ đệm. Lệnh nextLine() ngay sau đó sẽ đọc ký tự '\\n' này và bỏ qua việc nhập chuỗi của người dùng. Cách xử lý: Thêm một dòng 'sc.nextLine();' ngay sau lệnh đọc số để dọn sạch bộ đệm trước khi gọi nextLine() đọc chuỗi thực sự.",
        "metadata": {"source": "Chuong_2_Lap_trinh_co_ban_Java.pdf", "difficulty": "basic"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 4,
        "section_title": "Mẫu khóa chỉnh sửa ô và khôi phục dòng chọn trên JTable Swing",
        "topic_type": "gui_code",
        "content": "1. Khóa không cho người dùng sửa trực tiếp trên ô JTable: Tạo DefaultTableModel override lại hàm isCellEditable: DefaultTableModel model = new DefaultTableModel(headers, 0) { @Override public boolean isCellEditable(int r, int c) { return false; } }; 2. Đưa dữ liệu từ dòng được chọn ngược lại Form nhập liệu: int row = table.getSelectedRow(); if (row >= 0) { txtMa.setText(model.getValueAt(row, 0).toString()); txtTen.setText(model.getValueAt(row, 1).toString()); }",
        "metadata": {"source": "Chuong_4_Thiet_ke_giao_dien_Java_Swing.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 6,
        "section_title": "Chẩn đoán Lỗi ClassNotFoundException: com.mysql.cj.jdbc.Driver",
        "topic_type": "error_case",
        "content": "Nguyên nhân: Dự án Java thiếu tệp thư viện driver kết nối MySQL (mysql-connector-j-8.x.x.jar). Cách khắc phục trong VS Code: 1. Mở cửa sổ Explorer bên trái; 2. Tìm mục 'JAVA PROJECTS' -> cuộn xuống 'Referenced Libraries'; 3. Bấm dấu cộng '+' và chọn đường dẫn tới tệp mysql-connector-j-8.x.x.jar trên máy tính.",
        "metadata": {"source": "Java_Error_KB_2026", "difficulty": "intermediate"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 6,
        "section_title": "Chẩn đoán Lỗi Communications link failure / Access denied trong JDBC",
        "topic_type": "error_case",
        "content": "1. Lỗi 'Communications link failure': Do dịch vụ MySQL trong XAMPP chưa được bật (Start), hoặc URL sai cổng 3306. 2. Lỗi 'Access denied for user': Do nhập sai Username (mặc định là 'root') hoặc sai Password (XAMPP mặc định là chuỗi rỗng ''). 3. Lỗi 'Unknown database': Do nhập sai tên CSDL trong chuỗi URL kết nối 'jdbc:mysql://localhost:3306/ten_csdl'.",
        "metadata": {"source": "Java_Error_KB_2026", "difficulty": "intermediate"}
    }
]

def main():
    print("=" * 70)
    print("🚀 BẮT ĐẦU NẠP VÉT CẠN KHO TRI THỨC BỔ SUNG LÊN SUPABASE")
    print("=" * 70)
    
    total = len(exhaustive_chunks)
    success = 0
    
    for idx, chunk in enumerate(exhaustive_chunks, start=1):
        try:
            res = supabase.table("knowledge_vectors").insert(chunk).execute()
            print(f" [{idx}/{total}] Nạp thành công ({chunk['course_code']}): {chunk['section_title']}")
            success += 1
        except Exception as e:
            print(f" [{idx}/{total}] Lỗi nạp '{chunk['section_title']}': {e}")
            
    print("=" * 70)
    print(f"🎉 HOÀN THÀNH: Đã nạp thành công {success}/{total} đoạn tri thức vét cạn!")
    print("=" * 70)

if __name__ == "__main__":
    main()
