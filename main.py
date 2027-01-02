import os
import sys
import traceback
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from google import genai

app = FastAPI(title="AI Teaching Assistant Socratic API", version="2.0")

# 1. CORS Middleware cho phép kết nối từ GitHub Pages & mọi tên miền
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Đọc biến môi trường hệ thống
SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")

# 3. Khởi tạo Supabase Client
supabase: Optional[Client] = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("✅ Đã kết nối Supabase Cloud!")
    except Exception as e:
        print(f"❌ Lỗi kết nối Supabase: {e}")

# 4. Model tiếp nhận Request từ index.html (Hỗ trợ cả 'question' lẫn 'message')
class ChatRequest(BaseModel):
    question: Optional[str] = None
    message: Optional[str] = None
    course_code: Optional[str] = "CSHARP_CD"
    history: Optional[List[dict]] = []

def get_gemini_client():
    key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
    if not key:
        return None
    try:
        # Bắt buộc chỉ định phiên bản API v1beta để hỗ trợ text-embedding-004
        return genai.Client(api_key=key, http_options={"api_version": "v1beta"})
    except Exception as e:
        try:
            return genai.Client(api_key=key)
        except Exception as e2:
            print(f"⚠️ Lỗi khởi tạo genai.Client: {e2}")
            return None

def retrieve_knowledge_context(question: str, course_code: str = "CSHARP_CD", top_k: int = 5):
    clean_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    TARGET_DIM = 768
    raw_vec = []

    client = get_gemini_client()
    if not client:
        print("❌ LỖI RAG: Thiếu GEMINI_API_KEY trên Render!")
        return []

    # Thử danh sách mô hình Embedding an toàn
    embedding_models = ["gemini-embedding-2", "gemini-embedding-001"]
    for model_name in embedding_models:
        try:
            res = client.models.embed_content(
                model=model_name,
                contents=question
            )
            if hasattr(res, 'embedding') and hasattr(res.embedding, 'values'):
                raw_vec = [float(x) for x in res.embedding.values]
                break
            elif hasattr(res, 'embeddings') and res.embeddings:
                emb = res.embeddings
                if isinstance(emb, list) and len(emb) > 0:
                    first = emb[0]
                    raw_vec = [float(x) for x in (first.values if hasattr(first, 'values') else first)]
                    break
                elif hasattr(emb, 'values'):
                    raw_vec = [float(x) for x in emb.values]
                    break
        except Exception as e:
            print(f"⚠️ Lỗi khi thử model {model_name}: {e}")
            continue

    if not raw_vec or not supabase:
        print("❌ LỖI RAG: Không thể tạo vector embedding!")
        return []

    # Chuẩn hóa vector 768 chiều
    if len(raw_vec) >= TARGET_DIM:
        query_vector = [float(x) for x in raw_vec[:TARGET_DIM]]
    else:
        query_vector = [float(x) for x in raw_vec] + [0.0] * (TARGET_DIM - len(raw_vec))

    try:
        rpc_res = supabase.rpc(
            "match_knowledge_vectors",
            {
                "query_embedding": query_vector,
                "match_threshold": 0.2,
                "match_count": top_k,
                "p_course_code": clean_code
            }
        ).execute()

        return rpc_res.data if rpc_res.data else []
    except Exception as e:
        print(f"❌ Lỗi Supabase RPC Query: {e}")
        return []

@app.get("/")
def read_root():
    return {"status": "ok", "message": "AI Teaching Assistant Backend is Live!"}

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        # Lấy câu hỏi linh hoạt từ 'question' hoặc 'message'
        user_query = (req.question or req.message or "").strip()
        course_code = req.course_code.strip().upper() if req.course_code else "CSHARP_CD"

        if not user_query:
            raise HTTPException(status_code=400, detail="Câu hỏi không được rỗng")

        # 1. Tìm kiếm tri thức RAG
        context_chunks = retrieve_knowledge_context(user_query, course_code=course_code, top_k=5)
        print(f"🔍 [DEBUG API] Tóm tắt kết quả tìm kiếm cho câu '{user_query[:30]}...':")
        print(f"   -> Số đoạn tri thức tìm thấy: {len(context_chunks)}")

        # 2. Định dạng nguồn trích dẫn khớp 100% với index.html (sources_used)
        sources_used = []
        for c in context_chunks:
            meta = c.get("metadata", {}) if isinstance(c.get("metadata"), dict) else {}
            src_file = meta.get("source") or meta.get("source_file") or c.get("source_file") or "Giáo trình"
            sources_used.append({
                "chapter_id": c.get("chapter_id", 1),
                "section_title": c.get("section_title", "Bài giảng"),
                "source_file": src_file
            })

        # 3. Tạo Socratic Prompt
        if context_chunks:
            context_str = "\n\n".join([
                f"--- [Trích từ {c.get('section_title', 'Bài giảng')} - Chương {c.get('chapter_id', '?')}] ---\n{c.get('content', '')}"
                for c in context_chunks
            ])
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Dựa vào tri thức bài giảng sau đây:
{context_str}

Câu hỏi của sinh viên: "{user_query}"

HƯỚNG DẪN TRẢ LỜI SỰ PHẠM (SOCRATIC):
1. Giải thích ngắn gọn khái niệm trọng tâm.
2. Trích dẫn rõ tên Chương/Mục giáo trình đã cung cấp.
3. Đặt 1 câu hỏi gợi mở hoặc bài tập thực hành nhỏ để sinh viên tự khắc sâu kiến thức."""
        else:
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Hiện chưa tìm thấy đoạn giáo trình trực tiếp cho câu hỏi: "{user_query}".
Hãy phản hồi lịch sự, giải thích ngắn gọn theo kiến thức chuẩn của môn {course_code} và nhắc sinh viên cung cấp thêm thông tin chi tiết hoặc kiểm tra lại tên bài học."""

        client = get_gemini_client()
        if not client:
            return {
                "answer": "⚠️ Hệ thống đang bảo trì chìa khóa AI (GEMINI_API_KEY). Vui lòng liên hệ Quản trị viên!",
                "sources_used": []
            }

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=socratic_prompt
        )

        reply_text = response.text if response and hasattr(response, 'text') else "Khởi tạo phản hồi thất bại."

        # 4. Trả về đúng tên thuộc tính 'answer' và 'sources_used' mà index.html yêu cầu
        return {
            "answer": reply_text,
            "sources_used": sources_used
        }

    except Exception as err:
        print("❌ [CRITICAL ERROR IN /api/chat]:")
        traceback.print_exc()
        return {
            "answer": f"⚠️ Đã xảy ra lỗi xử lý trên hệ thống: {str(err)}",
            "sources_used": []
        }
