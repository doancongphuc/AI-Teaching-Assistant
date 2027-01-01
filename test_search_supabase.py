import sys
from supabase import create_client, Client

# Tối ưu hiển thị Tiếng Việt trên Terminal Windows
if sys.platform == "win32":
 #   sys.stdout.reconfigure(encoding='utf-8')
   if hasattr(sys.stdout, "reconfigure"):
     sys.stdout.reconfigure(encoding="utf-8")
# 1. THÔNG SỐ KẾT NỐI SUPABASE

SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 2. HÀM TRUY VẤN TÌM KIẾM TRI THỨC PHÂN LOẠI
def search_knowledge(keyword: str, course_code: str = None):
    print(f"\n TRUY VẤN TRI THỨC VỚI TỪ KHÓA: '{keyword}' (Môn: {course_code if course_code else 'Tất cả'})")
    print("=" * 75)
    
    # Bắt đầu truy vấn từ bảng knowledge_vectors
    query = supabase.table("knowledge_vectors").select("*")
    
    # Lọc theo mã môn học nếu có chỉ định (MYSQL_TC hoặc JAVA_CD)
    if course_code:
        query = query.eq("course_code", course_code)
        
    # Tìm kiếm tương đối (không phân biệt hoa thường) trên tiêu đề hoặc nội dung
    query = query.or_(f"content.ilike.%{keyword}%,section_title.ilike.%{keyword}%")
    
    try:
        response = query.execute()
        results = response.data
        
        if not results:
            print(" Không tìm thấy đoạn tri thức nào phù hợp.")
            return
            
        print(f" Tìm thấy {len(results)} đoạn tri thức phù hợp:\n")
        for idx, item in enumerate(results, start=1):
            print(f"[{idx}] MÔN: {item['course_code']} | CHƯƠNG {item['chapter_id']}: {item['section_title']}")
            print(f"    - Phân loại: {item['topic_type']}")
            print(f"    - Trích đoạn nội dung: {item['content'][:140]}...")
            print(f"    - File nguồn: {item['metadata'].get('source', 'N/A')}")
            print("-" * 75)
            
    except Exception as e:
        print(" Lỗi khi thực hiện truy vấn:", e)

# 3. CHẠY CÁC THỬ NGHIỆM TRUY VẤN
if __name__ == "__main__":
    # Thử nghiệm 1: Tìm kiếm phép JOIN trong môn MySQL
    search_knowledge("JOIN", course_code="MYSQL_TC")
    
    # Thử nghiệm 2: Tìm kiếm kết nối JDBC trong môn Java
    search_knowledge("JDBC", course_code="JAVA_CD")
    
    # Thử nghiệm 3: Tìm kiếm các trường hợp "Lỗi" thực hành trên toàn hệ thống
    search_knowledge("Lỗi")
