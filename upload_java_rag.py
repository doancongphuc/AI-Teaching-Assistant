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

# 2. KHO TRI THỨC CHUẨN HÓA MÔN LẬP TRÌNH JAVA (KHỐI CAO ĐẲNG)
java_chunks = [
    # --- CHƯƠNG 1 ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 1,
        "section_title": "1.1 Tổng quan ngôn ngữ Java & Kiến trúc JDK/JRE/JVM",
        "topic_type": "concept",
        "content": "Java là ngôn ngữ lập trình hướng đối tượng, độc lập nền tảng nhờ cơ chế Write Once, Run Anywhere (WORA). Kiến trúc Java gồm: JDK (Java Development Kit) cung cấp công cụ biên dịch (javac) và phát triển; JRE (Java Runtime Environment) cung cấp môi trường thực thi và thư viện chuẩn; JVM (Java Virtual Machine) là máy ảo biên dịch Bytecode (.class) thành mã máy tương ứng với từng hệ điều hành.",
        "metadata": {"source": "Chuong_1_Tong_quan_JAVA.pdf", "difficulty": "basic"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 1,
        "section_title": "1.2 Môi trường phát triển VS Code và Cấu trúc chương trình Java",
        "topic_type": "concept_and_guide",
        "content": "Phát triển Java trên VS Code yêu cầu cài đặt OpenJDK 21 và Extension Pack for Java. Cấu trúc một lớp Java chuẩn: class chứa hàm main chính public static void main(String[] args) - điểm bắt đầu thực thi chương trình. Biên dịch thủ công qua CLI: javac Main.java -> tạo ra Main.class; Thực thi: java Main.",
        "metadata": {"source": "Chuong_1_Tong_quan_JAVA.pdf", "difficulty": "basic"}
    },

    # --- CHƯƠNG 2 ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 2,
        "section_title": "2.1 Kiểu dữ liệu, Biến và Nhập/Xuất dữ liệu với Scanner",
        "topic_type": "java_syntax",
        "content": "Các kiểu dữ liệu nguyên thủy trong Java: byte, short, int, long, float, double, char, boolean. Lớp java.util.Scanner dùng nhập dữ liệu từ bàn phím: Scanner sc = new Scanner(System.in); int a = sc.nextInt(); String s = sc.nextLine(); Lưu ý lỗi trôi lệnh nextLine() sau khi đọc số: cần thêm sc.nextLine() để nuốt ký tự xuống dòng '\\n'. Xuất dữ liệu: System.out.println() hoặc System.printf() định dạng.",
        "metadata": {"source": "Chuong_2_Lap_trinh_co_ban_Java.pdf", "difficulty": "basic"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 2,
        "section_title": "2.2 Cấu trúc điều khiển và Mảng 1 chiều trong Java",
        "topic_type": "java_syntax",
        "content": "Cấu trúc rẽ nhánh (if-else, switch-case) và vòng lặp (for, while, do-while, for-each). Mảng 1 chiều: int[] arr = new int[n]; Duyệt mảng bằng vòng lặp for-each: for (int x : arr) { System.out.println(x); }. Lớp java.util.Arrays cung cấp các phương thức tiện ích như Arrays.sort(arr) và Arrays.toString(arr).",
        "metadata": {"source": "Chuong_2_Lap_trinh_co_ban_Java.pdf", "difficulty": "basic"}
    },

    # --- CHƯƠNG 3 ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 3,
        "section_title": "3.1 Lớp (Class), Đối tượng (Object) và Hàm khởi tạo (Constructor)",
        "topic_type": "oop_concept",
        "content": "Lớp (Class) là khuôn mẫu định nghĩa các thuộc tính (fields) và phương thức (methods). Đối tượng (Object) là một thể hiện cụ thể tạo ra từ Lớp bằng từ khóa new. Hàm khởi tạo (Constructor) trùng tên với Lớp, không có kiểu trả về, dùng để khởi tạo giá trị ban đầu cho thuộc tính. Từ khóa 'this' dùng để tham chiếu đến thuộc tính/phương thức của chính đối tượng hiện tại nhằm phân biệt với tham số truyền vào.",
        "metadata": {"source": "Chuong_3_Lap_trinh_huong_doi_tuong.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 3,
        "section_title": "3.2 Các tính chất cốt lõi OOP: Đóng gói, Kế thừa, Đa hình",
        "topic_type": "oop_concept",
        "content": "1. Đóng gói (Encapsulation): Che giấu dữ liệu bằng phạm vi truy cập private, cung cấp phương thức Getter/Setter để truy xuất an toàn. 2. Kế thừa (Inheritance): Sử dụng từ khóa 'extends' để lớp con thừa hưởng thuộc tính/phương thức lớp cha. 3. Đa hình (Polymorphism): Ghi đè phương thức (@Override) ở lớp con và nạp chồng phương thức (Overloading) cùng tên khác tham số.",
        "metadata": {"source": "Chuong_3_Lap_trinh_huong_doi_tuong.pdf", "difficulty": "intermediate"}
    },

    # --- CHƯƠNG 4 ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 4,
        "section_title": "4.1 Thiết kế giao diện Desktop với Java Swing & JFrame/JPanel",
        "topic_type": "gui_concept",
        "content": "Thư viện javax.swing cung cấp các thành phần GUI: JFrame (cửa sổ chính), JPanel (panel chứa linh kiện), JLabel, JTextField, JButton, JTable, JComboBox. Trình quản lý bố cục (Layout Manager): FlowLayout, BorderLayout, GridLayout giúp sắp xếp vị trí các linh kiện trên giao diện tự động.",
        "metadata": {"source": "Chuong_4_Thiet_ke_giao_dien_Java_Swing.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 4,
        "section_title": "4.2 Xử lý sự kiện (Event Handling) và Bảng JTable trong Swing",
        "topic_type": "gui_code",
        "content": "Xử lý sự kiện click nút bấm với ActionListener: btnAdd.addActionListener(e -> { ... }); Đưa dữ liệu lên bảng JTable sử dụng DefaultTableModel: DefaultTableModel model = (DefaultTableModel) table.getModel(); model.addRow(new Object[]{st.getId(), st.getName(), st.getGpa()}); Khôi phục dữ liệu từ JTable khi click dòng bằng ListSelectionListener.",
        "metadata": {"source": "Chuong_4_Thiet_ke_giao_dien_Java_Swing.pdf", "difficulty": "intermediate"}
    },

    # --- CHƯƠNG 5 ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 5,
        "section_title": "5.1 Xử lý ngoại lệ (Exception Handling) trong Java",
        "topic_type": "java_syntax",
        "content": "Ngoại lệ (Exception) là lỗi phát sinh trong quá trình chạy chương trình. Khối try-catch-finally: đoạn mã có nguy cơ gây lỗi đặt trong try, xử lý lỗi tại catch, và khối finally luôn chạy (dùng để đóng tài nguyên file/connection). Cấu trúc: try { ... } catch (NumberFormatException e) { ... } catch (Exception e) { ... } finally { ... }.",
        "metadata": {"source": "Chuong_5_Xu_ly_du_lieu_tap_tin.pdf", "difficulty": "intermediate"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 5,
        "section_title": "5.2 Đọc/Ghi tập tin Văn bản (Text File) & Đóng gói Object Serialization",
        "topic_type": "file_io",
        "content": "1. Tập tin văn bản (Text file): Sử dụng BufferedReader / BufferedWriter hoặc Scanner / PrintWriter để đọc/ghi từng dòng chữ. 2. Tập tin nhị phân (Object Serialization): Đọc/Ghi trực tiếp đối tượng Lớp vào file sử dụng ObjectOutputStream / ObjectInputStream. Bắt buộc Lớp đối tượng phải implements java.io.Serializable.",
        "metadata": {"source": "Chuong_5_Xu_ly_du_lieu_tap_tin.pdf", "difficulty": "intermediate"}
    },

    # --- CHƯƠNG 6 ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 6,
        "section_title": "6.1 Kết nối CSDL MySQL qua JDBC Driver và Lớp Connection",
        "topic_type": "jdbc_syntax",
        "content": "JDBC (Java Database Connectivity) là API kết nối Java với CSDL. Các bước kết nối: 1. Nạp Driver: Class.forName('com.mysql.cj.jdbc.Driver'); 2. Mở kết nối: Connection conn = DriverManager.getConnection('jdbc:mysql://localhost:3306/db_name', 'root', 'password'); 3. Tạo câu lệnh SQL với PreparedStatement để chống tấn công SQL Injection.",
        "metadata": {"source": "Chuong_6_Ket_noi_CSDL_JDBC_MySQL.pdf", "difficulty": "advanced"}
    },
    {
        "course_code": "JAVA_CD",
        "chapter_id": 6,
        "section_title": "6.2 Mô hình Thiết kế DAO (Data Access Object) & Thao tác CRUD",
        "topic_type": "architecture_pattern",
        "content": "Mô hình DAO tách biệt logic xử lý CSDL ra khỏi giao diện GUI. Cấu trúc gồm: 1. Entity Class (SinhVien.java); 2. DAO Class (SinhVienDAO.java) chứa các phương thức CRUD (getAll(), insert(), update(), delete()); 3. GUI Class (SinhVienFrame.java) gọi DAO để lấy dữ liệu. Sử dụng ResultSet để duyệt dữ liệu trả về từ câu lệnh SELECT: while(rs.next()) { ... }.",
        "metadata": {"source": "Chuong_6_Ket_noi_CSDL_JDBC_MySQL.pdf", "difficulty": "advanced"}
    },

    # --- NGÂN HÀNG CHẨN ĐOÁN LỖI THỰC HÀNH JAVA ---
    {
        "course_code": "JAVA_CD",
        "chapter_id": 99,
        "section_title": "Ngân hàng Chẩn đoán Lỗi Thực hành Lập trình Java",
        "topic_type": "error_case",
        "content": "Danh mục lỗi thực hành Java thường gặp: 1. NullPointerException (gọi phương thức/thuộc tính trên đối tượng null); 2. ArrayIndexOutOfBoundsException (truy cập chỉ số mảng vượt ngoài độ dài); 3. NumberFormatException (ép chuỗi sang số thất bại khi nhập chữ); 4. ClassNotFoundException (thiếu file JAR JDBC Driver trong thư viện dự án); 5. SQLException (lỗi câu lệnh SQL, sai tên bảng/cột hoặc sai cổng MySQL 3306); 6. NotSerializableException (quên implements Serializable khi ghi Object vào file).",
        "metadata": {"source": "Java_Error_KB_2026", "difficulty": "all"}
    }
]

# 3. THỰC THI NẠP DỮ LIỆU BẮT ĐẦU
def main():
    print("=" * 60)
    print("BẮT ĐẦU NẠP KHO TRI THỨC LẬP TRÌNH JAVA (KHỐI CAO ĐẲNG) LÊN SUPABASE")
    print("=" * 60)

    total = len(java_chunks)
    success_count = 0

    for idx, chunk in enumerate(java_chunks, start=1):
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
