import sys
from supabase import create_client
from google import genai

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# 1. THÔNG SỐ CẤU HÌNH
SUPABASE_URL = "[suspicious link removed]"
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
ai_client = genai.Client(api_key=GEMINI_API_KEY)

def generate_vector(text: str):
    """Hàm gọi Gemini API biến văn bản thành Vector (768 chiều)"""
    try:
        response = ai_client.models.embed_content(
            model="text-embedding-004",
            contents=text
        )
        return response.embeddings.values
    except Exception as e:
        print("Lỗi tạo Embedding:", e)
        return None

def main():
    print("🚀 Đang tải toàn bộ tri thức từ Supabase để chuyển đổi Vector...")
    
    # Lấy các bản ghi chưa có vector embedding
    records = supabase.table("knowledge_vectors").select("id, section_title, content").is_("embedding", "null").execute().data
    
    if not records:
        print("✅ Tất cả tri thức đã được nhúng Vector thành công!")
        return

    print(f"📌 Tìm thấy {len(records)} đoạn tri thức cần tạo Vector.")
    
    for idx, item in enumerate(records, start=1):
        # Trộn tiêu đề và nội dung để tạo Vector ngữ nghĩa toàn diện
        full_text = f"{item['section_title']}: {item['content']}"
        vector = generate_vector(full_text)
        
        if vector:
            supabase.table("knowledge_vectors").update({"embedding": vector}).eq("id", item["id"]).execute()
            print(f" [{idx}/{len(records)}] Đã cập nhật Vector cho: {item['section_title']}")

    print("🎉 Hoàn thành nhúng Vector Embedding cho toàn bộ kho tri thức!")

if __name__ == "__main__":
    main()
