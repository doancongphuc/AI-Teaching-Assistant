"""
SCRIPT NẠP KHO TRI THỨC VÀ TẠO EMBEDDING RAG TỰ ĐỘNG CHO CẢ 3 MÔN HỌC LÊN SUPABASE CLOUD
(Sửa dứt điểm lỗi ContentEmbedding JSON serializable, 1536d vector & topic_type NOT NULL)

Dự án NCKH 2026-2027: Trợ lý AI Sư phạm Bối cảnh hóa (Contextual Socratic AI Tutor)
"""

import os
import sys
import time
import argparse
from typing import List, Dict, Any

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import pypdf
    def extract_pdf_text(filepath: str) -> str:
        reader = pypdf.PdfReader(filepath)
        text = ""
        for page in reader.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
        return text
except ImportError:
    try:
        import PyPDF2
        def extract_pdf_text(filepath: str) -> str:
            reader = PyPDF2.PdfReader(filepath)
            text = ""
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
            return text
    except ImportError:
        print("⚠️ Chưa cài pypdf hoặc PyPDF2. Hãy chạy: pip install pypdf supabase google-genai python-dotenv")
        sys.exit(1)

try:
    from supabase import create_client, Client
except ImportError:
    print("⚠️ Chưa cài supabase. Hãy chạy: pip install supabase")
    sys.exit(1)

try:
    from google import genai
    from google.genai import types
    genai_client_available = True
except ImportError:
    genai_client_available = False
    try:
        import google.generativeai as genai_legacy
    except ImportError:
        print("⚠️ Chưa cài google-genai. Hãy chạy: pip install google-genai")
        sys.exit(1)

SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImlzaGZ6YXNpb2h6emdhYXFlb3dmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTgxODQ0NzYsImV4cCI6MjExMzc2MDQ3Nn0.NAL1XfW6-xfTR7LTsCAVcTIjbgRBDjOy9Azvx8_Ooqs" # service_role key 
GEMINI_API_KEY = "AIzaSyBeosQf2PZ0Z0M1lFeR_uZo7LdV-H1j9ic"

EMBEDDING_MODELS = ["text-embedding-004", "gemini-embedding-2", "models/text-embedding-004", "embedding-001"]
TARGET_DIMENSION = 1536  # Khớp chính xác cột vector(1536) của Supabase

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

COURSES_CONFIG = {
    "CSHARP_CD": {
        "name": "Lập trình C# (Trình độ Cao đẳng)",
        "description": "Giáo trình C# cơ bản, OOP C#, Windows Forms Desktop App & Tương tác CSDL ADO.NET SQL Server",
        "sources": [
            {"file_name": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter_id": 1, "default_title": "Chương 1: Tổng quan C# & Cấu trúc điều khiển cơ bản"},
            {"file_name": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter_id": 2, "default_title": "Chương 2: Lập trình hướng đối tượng OOP trong C#"},
            {"file_name": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter_id": 3, "default_title": "Chương 3: Lập trình giao diện Desktop WinForms & DataGridView"},
            {"file_name": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter_id": 4, "default_title": "Chương 4: Tương tác CSDL SQL Server với ADO.NET"}
        ]
    },
    "JAVA_CD": {
        "name": "Lập trình Java (Trình độ Cao đẳng)",
        "description": "Cú pháp Java, OOP, Java Swing GUI, Exceptions, Collections File I/O & Kết nối CSDL JDBC MySQL",
        "sources": [
            {"file_name": "Chuong 1 - Tong quan JAVA.pdf", "chapter_id": 1, "default_title": "Chương 1: Tổng quan Java & Môi trường phát triển JDK"},
            {"file_name": "Chuong 2 - Cau truc dieu khien & Lap trinh co ban trong Java.pdf", "chapter_id": 2, "default_title": "Chương 2: Cấu trúc điều khiển & Lập trình cơ bản trong Java"},
            {"file_name": "Chuong 3 - Lap trinh huong doi tuong.pdf", "chapter_id": 3, "default_title": "Chương 3: Lập trình hướng đối tượng OOP trong Java"},
            {"file_name": "Chuong 4 -Thiet ke giao dien Java_Swing.pdf", "chapter_id": 4, "default_title": "Chương 4: Thiết kế giao diện Desktop Java Swing & Event Handling"},
            {"file_name": "Chuong 5 - Xu ly du lieu tap tin.pdf", "chapter_id": 5, "default_title": "Chương 5: Xử lý ngoại lệ, Collections & Dữ liệu tập tin I/O"},
            {"file_name": "Chuong 6 - Ket noi CSDL_JDBC_MySQL.pdf", "chapter_id": 6, "default_title": "Chương 6: Kết nối CSDL MySQL với JDBC & Mô hình DAO"}
        ]
    },
    "MYSQL_TC": {
        "name": "Hệ quản trị CSDL MySQL (Trình độ Trung cấp)",
        "description": "Tổng quan CSDL, Cài đặt XAMPP/phpMyAdmin, Ngôn ngữ SQL DDL/DML, Quản trị, Phân quyền & Sao lưu CSDL",
        "sources": [
            {"file_name": "1.Bai giang CSDL MySQL - Chuong 1.pdf", "chapter_id": 1, "default_title": "Chương 1: Tổng quan CSDL & Hệ quản trị CSDL MySQL"},
            {"file_name": "2.Bai giang CSDL MySQL - Chuong 2.pdf", "chapter_id": 2, "default_title": "Chương 2: Cài đặt, Cấu trúc hệ thống & Quản lý người dùng MySQL"},
            {"file_name": "3.Bai giang CSDL MySQL - Chuong 3.pdf", "chapter_id": 3, "default_title": "Chương 3: Ngôn ngữ SQL - DDL, DML & Truy vấn cơ bản đến nâng cao"},
            {"file_name": "4.Bai giang CSDL MySQL - Chuong 4 .pdf", "chapter_id": 4, "default_title": "Chương 4: Quản trị CSDL, Phân quyền, Sao lưu & Tối ưu hóa MySQL"}
        ]
    }
}

ai_client = None

def init_clients():
    global ai_client
    if not SUPABASE_URL or not SUPABASE_KEY or not GEMINI_API_KEY:
        print("❌ LỖI: Chưa có đủ thông số trong tệp .env!")
        sys.exit(1)
        
    supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    
    if genai_client_available:
        try:
            ai_client = genai.Client(api_key=GEMINI_API_KEY)
        except Exception:
            ai_client = None

    if not ai_client and 'genai_legacy' in globals():
        try:
            genai_legacy.configure(api_key=GEMINI_API_KEY)
        except Exception:
            pass
            
    return supabase_client


def generate_embedding(text: str) -> List[float]:
    """
    Tạo Vector Embedding từ text và ÉP KIỂU thuần Python list[float]
    Tránh tuyệt đối lỗi 'Object of type ContentEmbedding is not JSON serializable'
    """
    raw_vec = []
    for model_name in EMBEDDING_MODELS:
        try:
            if ai_client:
                res = None
                try:
                    res = ai_client.models.embed_content(
                        model=model_name,
                        contents=text,
                        config=types.EmbedContentConfig(output_dimensionality=TARGET_DIMENSION)
                    )
                except Exception:
                    res = ai_client.models.embed_content(
                        model=model_name,
                        contents=text
                    )
                
                if hasattr(res, 'embedding'):
                    emb_obj = res.embedding
                    if hasattr(emb_obj, 'values') and emb_obj.values:
                        raw_vec = [float(x) for x in emb_obj.values]
                elif hasattr(res, 'embeddings') and res.embeddings:
                    emb_list = res.embeddings
                    if isinstance(emb_list, list) and len(emb_list) > 0:
                        first_item = emb_list[0]
                        if hasattr(first_item, 'values') and first_item.values:
                            raw_vec = [float(x) for x in first_item.values]
                        elif isinstance(first_item, (list, tuple)):
                            raw_vec = [float(x) for x in first_item]
                    elif hasattr(emb_list, 'values') and emb_list.values:
                        raw_vec = [float(x) for x in emb_list.values]

            elif 'genai_legacy' in globals():
                res = genai_legacy.embed_content(
                    model=model_name if model_name.startswith("models/") else f"models/{model_name}",
                    content=text
                )
                if isinstance(res, dict) and 'embedding' in res:
                    raw_vec = [float(x) for x in res['embedding']]

            if raw_vec:
                break
        except Exception:
            continue

    if not raw_vec:
        return []

    if len(raw_vec) >= TARGET_DIMENSION:
        return [float(x) for x in raw_vec[:TARGET_DIMENSION]]
    else:
        padding = [0.0] * (TARGET_DIMENSION - len(raw_vec))
        return [float(x) for x in raw_vec] + padding


def chunk_text_by_words(text: str, words_per_chunk: int = 350, overlap_words: int = 40) -> List[str]:
    words = text.split()
    if not words:
        return []
    chunks = []
    i = 0
    while i < len(words):
        chunk_words = words[i:i + words_per_chunk]
        chunk_str = " ".join(chunk_words).strip()
        if len(chunk_str) > 30:
            chunks.append(chunk_str)
        i += (words_per_chunk - overlap_words)
    return chunks


def extract_section_title(chunk_text: str, default_title: str) -> str:
    lines = [l.strip() for l in chunk_text.split("\n") if l.strip()]
    for line in lines[:3]:
        if any(line.lower().startswith(prefix) for prefix in ["bài", "mục", "chương", "1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9."]):
            if len(line) < 100:
                return line
    return default_title


def ingest_course(supabase: Client, course_code: str, config: Dict[str, Any]) -> int:
    print(f"\n==================================================================")
    print(f"📘 ĐANG XỬ LÝ MÔN HỌC: [{course_code}] - {config['name']}")
    print(f"==================================================================")

    try:
        supabase.table("courses").upsert({
            "code": course_code,
            "name": config["name"],
            "description": config["description"]
        }).execute()
        print(f"✅ Đã cập nhật môn '{course_code}' vào bảng `courses`!")
    except Exception as e:
        print(f"⚠️ Bỏ qua bảng `courses`: {e}")

    course_records = 0

    for item in config["sources"]:
        file_name = item["file_name"]
        file_path = os.path.join(BASE_DIR, file_name)
        chapter_id = item["chapter_id"]
        default_title = item["default_title"]

        if not os.path.exists(file_path):
            print(f"❌ Không tìm thấy file '{file_name}'. Bỏ qua...")
            continue

        print(f"\n📄 Đang đọc file: {file_name} (Chương {chapter_id})...")
        raw_text = extract_pdf_text(file_path)

        if not raw_text.strip():
            print(f"⚠️ File '{file_name}' rỗng. Bỏ qua...")
            continue

        chunks = chunk_text_by_words(raw_text, words_per_chunk=350, overlap_words=40)
        print(f"   -> Đã phân tách thành {len(chunks)} đoạn tri thức (chunks).")

        for idx, chunk in enumerate(chunks, 1):
            sec_title = extract_section_title(chunk, default_title)
            embedding_vector = generate_embedding(chunk)

            if not embedding_vector or len(embedding_vector) != TARGET_DIMENSION:
                print(f"   ⚠️ Lỗi vector hóa chunk [{idx}/{len(chunks)}]. Bỏ qua...")
                continue

            record = {
                "course_code": course_code,
                "chapter_id": chapter_id,
                "section_title": sec_title,
                "topic_type": "Lý thuyết & Thực hành",
                "content": chunk,
                "embedding": embedding_vector,
                "metadata": {
                    "source": file_name,
                    "chunk_index": idx,
                    "total_chunks": len(chunks)
                }
            }

            try:
                supabase.table("knowledge_vectors").insert(record).execute()
                course_records += 1
                print(f"   ✅ [Thành công {idx}/{len(chunks)}] Chương {chapter_id} - Vector 1536d - '{sec_title[:30]}...'")
            except Exception as e:
                print(f"   ❌ Lỗi insert Supabase: {e}")

            time.sleep(0.2)

    print(f"\n🎉 Hoàn tất môn [{course_code}]: Đã nạp thành công {course_records} vectors (1536d)!")
    return course_records


def main():
    parser = argparse.ArgumentParser(description="Script Nạp Tri Thức RAG Fix Full Errors")
    parser.add_argument("--course", type=str, choices=["CSHARP_CD", "JAVA_CD", "MYSQL_TC", "ALL"], default="ALL")
    args = parser.parse_args()

    print("🚀 BẮT ĐẦU CHƯƠNG TRÌNH NẠP KHO TRI THỨC RAG (DỨT ĐIỂM TOÀN BỘ LỖI)...")
    supabase = init_clients()

    target_courses = list(COURSES_CONFIG.keys()) if args.course == "ALL" else [args.course]
    grand_total = 0
    start_time = time.time()

    for code in target_courses:
        if code in COURSES_CONFIG:
            count = ingest_course(supabase, code, COURSES_CONFIG[code])
            grand_total += count

    elapsed = time.time() - start_time
    print("\n" + "="*70)
    print(f"🏆 TỔNG KẾT NẠP KHO TRI THỨC LÊN SUPABASE CLOUD")
    print(f"⏱️ Thời gian thực thi : {elapsed/60:.2f} phút")
    print(f"📦 Tổng số đoạn tri thức đã lưu: {grand_total} vectors (chuẩn 1536 chiều)")
    print("="*70)

if __name__ == "__main__":
    main()
