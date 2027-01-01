import os
import sys
from supabase import create_client, Client

# Tối ưu hiển thị Tiếng Việt trên Terminal Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# 1. THÔNG SỐ KẾT NỐI SUPABASE CỦA BẠN
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key (hoặc anon key) vào đây

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 2. KHO TRI THỨC CHUẨN HÓA MÔN MYSQL (KHỐI TRUNG CẤP)
mysql_chunks = [
    # --- CHƯƠNG 1 ---
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 1,
        "section_title": "1.1 Khái niệm CSDL và Hệ quản trị CSDL (DBMS)",
        "topic_type": "concept",
        "content": "Cơ sở dữ liệu (CSDL) là tập hợp có tổ chức của các dữ liệu có liên quan được lưu trữ trên thiết bị nhớ (đĩa từ, băng từ) nhằm phục vụ việc khai thác thông tin của nhiều người dùng và ứng dụng khác nhau. Hệ quản trị CSDL (DBMS - Database Management System) là phần mềm cho phép mô tả, lưu giữ, thao tác và xử lý các dữ liệu trong CSDL, đồng thời bảo đảm an toàn và bảo mật dữ liệu. DBMS gồm 4 nhóm chức năng cốt lõi: 1. Định nghĩa dữ liệu; 2. Cập nhật và truy xuất dữ liệu; 3. Bảo mật và an toàn; 4. Giao diện lập trình.",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "basic"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 1,
        "section_title": "1.2 Mô hình CSDL Quan hệ (RDBMS)",
        "topic_type": "concept",
        "content": "Trong CSDL Quan hệ (RDBMS): Dữ liệu được tổ chức dưới dạng các Bảng (Table) gồm các dòng và cột. Trường/Cột (Field/Column) đại diện cho thuộc tính. Bản ghi/Dòng (Record/Row) đại diện cho một đối tượng cụ thể. Khóa chính (Primary Key) là cột hoặc tập cột xác định duy nhất một dòng trong bảng (không chứa NULL, không trùng lặp). Khóa ngoại (Foreign Key) là cột tham chiếu đến khóa chính của bảng khác để thiết lập mối quan hệ.",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "basic"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 1,
        "section_title": "1.3 Giới thiệu MySQL & Mô hình Client-Server",
        "topic_type": "concept",
        "content": "MySQL là hệ quản trị CSDL quan hệ mã nguồn mở (RDBMS) nổi tiếng nhờ tốc độ xử lý nhanh, độ ổn định cao và bảo mật tốt. MySQL vận hành theo mô hình Client - Server: MySQL Server chạy ngầm trên máy chủ quản lý dữ liệu và xử lý truy vấn; MySQL Client (như phpMyAdmin, CLI) gửi yêu cầu bằng lệnh SQL và tiếp nhận kết quả phản hồi.",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "basic"}
    },

    # --- CHƯƠNG 2 ---
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 2,
        "section_title": "2.1 Môi trường XAMPP và Công cụ phpMyAdmin",
        "topic_type": "concept_and_guide",
        "content": "Phần mềm XAMPP tạo môi trường máy chủ cục bộ (Localhost / IP 127.0.0.1) tích hợp Apache, MySQL và phpMyAdmin. phpMyAdmin cho phép quản trị MySQL trực tiếp trên trình duyệt Web: Tạo CSDL (chọn bảng mã utf8mb4_unicode_ci), quản lý bảng, thêm/sửa/xóa cột, và Xuất/Nhập dữ liệu (Export/Import) dưới dạng file SQL hoặc CSV.",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "basic"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 2,
        "section_title": "2.2 Quản lý Tài khoản Người dùng & Lệnh DCL",
        "topic_type": "sql_syntax",
        "content": "Tài khoản trong MySQL có dạng 'username'@'hostname'. Tạo người dùng mới: CREATE USER 'svcntt01'@'localhost' IDENTIFIED BY '123456'; Đổi mật khẩu: ALTER USER 'svcntt01'@'localhost' IDENTIFIED BY 'NewPass@2026'; Xóa người dùng: DROP USER 'svcntt01'@'localhost'; Xem danh sách người dùng: SELECT User, Host FROM mysql.user;",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "basic"}
    },

    # --- CHƯƠNG 3 ---
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 3,
        "section_title": "3.1 Ngôn ngữ Định nghĩa Dữ liệu DDL (CREATE, ALTER, DROP)",
        "topic_type": "sql_syntax",
        "content": "Nhóm lệnh DDL dùng để định nghĩa cấu trúc bảng. Tạo bảng: CREATE TABLE tb_sinhvien (masv CHAR(5) PRIMARY KEY, hosv VARCHAR(30) NOT NULL, tensv VARCHAR(10) NOT NULL, ngaysinh DATE, makhoa CHAR(4), FOREIGN KEY (makhoa) REFERENCES tb_khoa(makhoa)); Sửa bảng (ALTER TABLE): thêm cột (ADD), sửa kiểu (CHANGE), xóa cột (DROP COLUMN). Xóa bảng: DROP TABLE tb_sinhvien;",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 3,
        "section_title": "3.2 Ngôn ngữ Thao tác Dữ liệu DML (INSERT, UPDATE, DELETE)",
        "topic_type": "sql_syntax",
        "content": "Nhóm lệnh DML thao tác trên bản ghi: 1. Thêm bản ghi: INSERT INTO tb_khoa (makhoa, tenkhoa) VALUES ('CNTT', 'Công nghệ thông tin'); 2. Cập nhật dữ liệu: UPDATE tb_sinhvien SET noisinh = 'Huế' WHERE masv = 'SV001'; (Lưu ý sư phạm: Luôn kiểm tra điều kiện WHERE trước khi chạy UPDATE để tránh ghi đè cả bảng). 3. Xóa bản ghi: DELETE FROM tb_sinhvien WHERE masv = 'SV101';",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 3,
        "section_title": "3.3 Truy vấn Dữ liệu SELECT và Phân biệt WHERE vs HAVING",
        "topic_type": "sql_syntax",
        "content": "Câu lệnh SELECT truy xuất dữ liệu: SELECT danh_sách_cột FROM danh_sách_bảng WHERE điều_kiện GROUP BY cột_gom_nhóm HAVING điều_kiện_nhóm ORDER BY cột ASC|DESC. Phân biệt: Mệnh đề WHERE lọc dữ liệu thô TRƯỚC KHI gom nhóm GROUP BY (không dùng hàm tổng hợp trong WHERE). Mệnh đề HAVING lọc các nhóm dữ liệu SAU KHI đã gom nhóm GROUP BY (bắt buộc dùng kèm hàm tổng hợp như COUNT, SUM, AVG).",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 3,
        "section_title": "3.4 Phép Kết nối Bảng (JOIN) & Hàm Thống kê",
        "topic_type": "sql_syntax",
        "content": "Kết nối bảng JOIN: SELECT sv.masv, sv.tensv, kq.diem FROM tb_sinhvien sv JOIN tb_ketqua kq ON sv.masv = kq.masv; Các hàm thống kê: COUNT(*), SUM(), AVG(), MIN(), MAX(). Ví dụ tìm điểm TB >= 7.0: SELECT masv, AVG(diem) AS dtb FROM tb_ketqua GROUP BY masv HAVING AVG(diem) >= 7.0;",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },

    # --- CHƯƠNG 4 ---
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 4,
        "section_title": "4.1 Phân quyền Truy cập (GRANT / REVOKE)",
        "topic_type": "sql_syntax",
        "content": "Phân quyền theo nguyên tắc quyền tối thiểu: Cấp quyền: GRANT SELECT, INSERT, UPDATE ON qlysinhvien.* TO 'sv01'@'localhost'; Cấp toàn quyền: GRANT ALL PRIVILEGES ON qlysinhvien.* TO 'giangvien'@'localhost'; Thu hồi quyền: REVOKE UPDATE ON qlysinhvien.* FROM 'sv01'@'localhost'; Xem quyền: SHOW GRANTS FOR 'sv01'@'localhost';",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 4,
        "section_title": "4.2 Sao lưu và Phục hồi Dữ liệu (Backup & Restore)",
        "topic_type": "concept_and_guide",
        "content": "Sao lưu (Export/Backup) xuất dữ liệu ra file SQL. Phục hồi (Import/Restore) khôi phục CSDL từ file SQL. Thao tác dòng lệnh CLI: Backup: mysqldump -u root -p qlysinhvien > backup.sql; Restore: mysql -u root -p qlysinhvien < backup.sql;",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 4,
        "section_title": "4.3 Tối ưu hóa Hiệu suất & Chỉ mục (INDEX & EXPLAIN)",
        "topic_type": "optimization",
        "content": "Tạo chỉ mục INDEX giúp tăng tốc tìm kiếm trên cột thường xuyên dùng ở điều kiện WHERE hoặc JOIN ON: CREATE INDEX idx_ketqua_masv ON tb_ketqua(masv); Lệnh EXPLAIN phân tích kế hoạch thực thi truy vấn của MySQL. Lưu ý: Không dùng hàm trên cột ở mệnh đề WHERE vì sẽ làm vô hiệu hóa INDEX.",
        "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "intermediate"}
    },

    # --- NGÂN HÀNG CHẨN ĐOÁN LỖI THỰC HÀNH ---
    {
        "course_code": "MYSQL_TC",
        "chapter_id": 99,
        "section_title": "Ngân hàng Chẩn đoán Lỗi Thực hành MySQL",
        "topic_type": "error_case",
        "content": "Danh mục lỗi thực hành thường gặp: Error 1064 (Lỗi cú pháp SQL, thiếu dấu phẩy/ngoặc), Error 1146 (Không tìm thấy bảng/gõ sai tên bảng), Error 1052 (Tên cột bị mơ hồ khi JOIN), Error 1215/1452 (Lỗi ràng buộc khóa ngoại - chèn dữ liệu con chưa có ở bảng cha), Error 1045 (Từ chối truy cập/sai mật khẩu), Error 1366/1292/1406 (Lỗi không tương hợp kiểu dữ liệu / định dạng ngày tháng YYYY-MM-DD / vượt quá độ dài VARCHAR).",
        "metadata": {"source": "MySQL_Error_KB_2026", "difficulty": "all"}
    }
]

# 3. THỰC THI NẠP DỮ LIỆU BẮT ĐẦU
def main():
    print("=" * 60)
    print("BẮT ĐẦU NẠP KHO TRI THỨC MYSQL (KHỐI TRUNG CẤP) LÊN SUPABASE")
    print("=" * 60)

    total = len(mysql_chunks)
    success_count = 0

    for idx, chunk in enumerate(mysql_chunks, start=1):
        try:
            res = supabase.table("knowledge_vectors").insert(chunk).execute()
            print(f" [{idx}/{total}] Nạp thành công: {chunk['section_title']}")
            success_count += 1
        except Exception as e:
            print(f" [{idx}/{total}] Lỗi khi nạp '{chunk['section_title']}': {e}")

    print("=" * 60)
    print(f"HOÀN THÀNH: Đã nạp thành công {success_count}/{total} đoạn tri thức!")
    print("=" * 60)

if __name__ == "__main__":
    main()
