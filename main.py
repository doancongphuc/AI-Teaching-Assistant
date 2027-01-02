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

# 1. Cấu hình CORS cho phép Web Chatbot truy cập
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

# 4. Model dữ liệu yêu cầu gửi từ Web Chatbot
class ChatRequest(BaseModel):
    message: str
    course_code: Optional[str] = "CSHARP_CD"
    history: Optional[List[dict]] = []

def get_gemini_client():
    """Khởi tạo Gemini Client an toàn từ API Key"""
    key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
    if not key:
        return None
    try:
        return genai.Client(api_key=key)
    except Exception as e:
        print(f"⚠️ Lỗi khởi tạo genai.Client: {e}")
        return None

def retrieve_knowledge_context(question: str, course_code: str = "CSHARP_CD", top_k: int = 5):
    """Hàm RAG tìm kiếm tri thức bài giảng trên Supabase (Vector 768d)"""
    clean_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    TARGET_DIM = 768
    raw_vec = []

    client = get_gemini_client()
    if not client:
        print("❌ LỖI RAG: Thiếu GEMINI_API_KEY trên Render!")
        return []

    try:
        res = client.models.embed_content(
            model="text-embedding-004",
            contents=question
        )
        if hasattr(res, 'embedding') and hasattr(res.embedding, 'values'):
            raw_vec = [float(x) for x in res.embedding.values]
        elif hasattr(res, 'embeddings') and res.embeddings:
            emb = res.embeddings
            if isinstance(emb, list) and len(emb) > 0:
                raw_vec = [float(x) for x in (emb.values if hasattr(emb, 'values') else emb[0])]
            elif hasattr(emb, 'values'):
                raw_vec = [float(x) for x in emb.values]
    except Exception as e:
        print(f"⚠️ Lỗi Gemini Embed API: {e}")
        return []

    if not raw_vec:
        return []

    # Chuẩn hóa vector về đúng 768 chiều
    if len(raw_vec) >= TARGET_DIM:
        query_vector = [float(x) for x in raw_vec[:TARGET_DIM]]
    else:
        query_vector = [float(x) for x in raw_vec] + [0.0] * (TARGET_DIM - len(raw_vec))

    if not supabase:
        print("❌ LỖI RAG: Chưa kết nối Supabase!")
        return []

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
        question = req.message.strip()
        course_code = req.course_code.strip().upper() if req.course_code else "CSHARP_CD"

        if not question:
            raise HTTPException(status_code=400, detail="Câu hỏi không được rỗng")

        # 1. Thực hiện RAG tìm tri thức bài giảng
        context_chunks = retrieve_knowledge_context(question, course_code=course_code, top_k=5)
        print(f"🔍 [DEBUG API] Số đoạn tri thức tìm thấy: {len(context_chunks)}")

        # 2. Xây dựng Ngữ cảnh & Prompt Socratic
        if context_chunks:
            context_str = "\n\n".join([
                f"--- [Trích từ {c.get('section_title', 'Bài giảng')} - Chương {c.get('chapter_id', '?')}] ---\n{c.get('content', '')}"
                for c in context_chunks
            ])
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Dựa vào tri thức bài giảng sau đây:
{context_str}

Câu hỏi của sinh viên: "{question}"

HƯỚNG DẪN TRẢ LỜI SỰ PHẠM (SOCRATIC):
1. Giải thích ngắn gọn khái niệm trọng tâm.
2. Trích dẫn rõ tên Chương/Mục giáo trình đã cung cấp.
3. Đặt 1 câu hỏi gợi mở hoặc bài tập thực hành nhỏ để sinh viên tự khắc sâu kiến thức.
"""
        else:
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Hiện chưa tìm thấy đoạn giáo trình trực tiếp cho câu hỏi: "{question}".
Hãy phản hồi lịch sự, giải thích ngắn gọn theo kiến thức chuẩn của môn {course_code} và nhắc sinh viên cung cấp thêm thông tin chi tiết hoặc kiểm tra lại tên bài học."""

        # 3. Gọi Gemini sinh câu trả lời
        client = get_gemini_client()
        if not client:
            return {
                "reply": "⚠️ Hệ thống đang bảo trì chìa khóa AI (GEMINI_API_KEY). Vui lòng liên hệ Quản trị viên!",
                "sources": []
            }

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=socratic_prompt
        )

        reply_text = response.text if response and hasattr(response, 'text') else "Khởi tạo phản hồi thất bại."

        return {
            "reply": reply_text,
            "sources": context_chunks
        }

    except Exception as err:
        print("❌ [CRITICAL ERROR IN /api/chat]:")
        traceback.print_exc()
        return {
            "reply": f"⚠️ Đã xảy ra lỗi xử lý trên hệ thống: {str(err)}",
            "sources": []
        }
