
import os
from supabase import create_client, Client

# --- THAY THÔNG SỐ CỦA BẠN VÀO ĐÂY ---
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Dán Project URL vào đây
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # Dán service_role key (hoặc anon key) vào đây

# Khởi tạo kết nối Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
 
# Đoạn tri thức mẫu môn MySQL đã chuẩn hóa
sample_chunk = {
    "course_code": "MYSQL_TC",
    "chapter_id": 1,
     "section_title": "1.1 Khái niệm CSDL và Hệ quản trị CSDL",
    "topic_type": "concept",
     "content": "Cơ sở dữ liệu (CSDL) là tập hợp có tổ chức của các dữ liệu có liên quan được lưu trữ trên thiết bị nhớ. DBMS là phần mềm cho phép mô tả, lưu giữ, thao tác và xử lý dữ liệu.",
     "metadata": {"source": "GT_MySQL_K49TC_DoanCongPhuc_2026.pdf", "difficulty": "basic"}
 }
 
try:
    print("Đang gửi dữ liệu mẫu lên Supabase...")
    response = supabase.table("knowledge_vectors").insert(sample_chunk).execute()
    print(" Nạp dữ liệu thành công! Kết quả từ Supabase:")
    print(response.data)
except Exception as e:
     print(" Lỗi kết nối:", e)
