"""
SCRIPT NẠP KHO TRI THỨC VÀ TẠO EMBEDDING RAG CHO MÔN LẬP TRÌNH JAVA (JAVA_CD)
Dự án NCKH 2026-2027: Trợ lý AI Sư phạm Bối cảnh hóa (Contextual Socratic AI Tutor)
"""

import os
import sys
import time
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
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 
GEMINI_API_KEY = "AIzaSyBeosQf2PZ0Z0M1lFeR_uZo7LdV-H1j9ic"


COURSE_CODE = "JAVA_CD"
COURSE_NAME = "Lập trình Java (Trình độ Cao đẳng)"
COURSE_DESC = "Cú pháp Java, OOP, Java Swing GUI, Exceptions, Collections File I/O & Kết nối CSDL JDBC MySQL"

EMBEDDING_MODELS = ["text-embedding-004", "gemini-embedding-2", "models/text-embedding-004", "embedding-001"]
TARGET_DIMENSION = 1536

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

JAVA_SOURCES = [
    {"file_name": "Chuong 1 - Tong quan JAVA.pdf", "chapter_id": 1, "default_title": "Chương 1: Tổng quan Java & Môi trường phát triển JDK"},
    {"file_name": "Chuong 2 - Cau truc dieu khien & Lap trinh co ban trong Java.pdf", "chapter_id": 2, "default_title": "Chương 2: Cấu trúc điều khiển & Lập trình cơ bản trong Java"},
    {"file_name": "Chuong 3 - Lap trinh huong doi tuong.pdf", "chapter_id": 3, "default_title": "Chương 3: Lập trình hướng đối tượng OOP trong Java"},
    {"file_name": "Chuong 4 -Thiet ke giao dien Java_Swing.pdf", "chapter_id": 4, "default_title": "Chương 4: Thiết kế giao diện Desktop Java Swing & Event Handling"},
    {"file_name": "Chuong 5 - Xu ly du lieu tap tin.pdf", "chapter_id": 5, "default_title": "Chương 5: Xử lý ngoại lệ, Collections & Dữ liệu tập tin I/O"},
    {"file_name": "Chuong 6 - Ket noi CSDL_JDBC_MySQL.pdf", "chapter_id": 6, "default_title": "Chương 6: Kết nối CSDL MySQL với JDBC & Mô hình DAO"}
]

ai_client = None

def init_clients():
    global ai_client
    if not SUPABASE_URL or not SUPABASE_KEY or not GEMINI_API_KEY:
        print("❌ LỖI: Chưa khai báo đủ SUPABASE_URL, SUPABASE_KEY, GEMINI_API_KEY trong tệp .env!")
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


def main():
    print(f"🚀 BẮT ĐẦU CHƯƠNG TRÌNH NẠP KHO TRI THỨC MÔN JAVA ({COURSE_CODE}) LÊN SUPABASE CLOUD...\n")
    supabase = init_clients()

    try:
        supabase.table("courses").upsert({
            "code": COURSE_CODE,
            "name": COURSE_NAME,
            "description": COURSE_DESC
        }).execute()
        print(f"✅ Đã cập nhật môn '{COURSE_CODE}' vào bảng `courses`!")
    except Exception as e:
        print(f"⚠️ Bỏ qua cập nhật bảng `courses`: {e}")

    total_records = 0
    start_time = time.time()

    for item in JAVA_SOURCES:
        file_name = item["file_name"]
        file_path = os.path.join(BASE_DIR, file_name)
        chapter_id = item["chapter_id"]
        default_title = item["default_title"]

        if not os.path.exists(file_path):
            print(f"❌ Không tìm thấy file '{file_name}' tại thư mục '{BASE_DIR}'. Bỏ qua...")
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
                "course_code": COURSE_CODE,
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
                total_records += 1
                print(f"   ✅ [Thành công {idx}/{len(chunks)}] Chương {chapter_id} - Vector 1536d - '{sec_title[:30]}...'")
            except Exception as e:
                print(f"   ❌ Lỗi insert Supabase: {e}")

            time.sleep(0.2)

    elapsed = time.time() - start_time
    print("\n" + "="*70)
    print(f"🎉 HOÀN THÀNH MÔN LẬP TRÌNH JAVA ({COURSE_CODE})!")
    print(f"⏱️ Thời gian thực thi : {elapsed/60:.2f} phút")
    print(f"📦 Tổng số đoạn tri thức đã nạp: {total_records} vectors (1536 chiều)")
    print("="*70)

if __name__ == "__main__":
    main()
