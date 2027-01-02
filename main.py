import os
import sys
import traceback
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client

# Import tương thích giữa SDK v2 (google-genai) và SDK v1 (google.generativeai)
genai_v2 = None
genai_v1 = None

try:
    from google import genai as genai_v2
    print("✅ Đã nạp thư viện google-genai (SDK v2 mới)")
except ImportError:
    pass

try:
    import google.generativeai as genai_v1
    print("✅ Đã nạp thư viện google.generativeai (SDK v1 legacy)")
except ImportError:
    pass

app = FastAPI(title="AI Teaching Assistant Socratic API", version="2.0")

# 1. CORS Middleware cho phép Web Chatbot kết nối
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

# 4. Model tiếp nhận dữ liệu từ index.html
class ChatRequest(BaseModel):
    question: Optional[str] = None
    message: Optional[str] = None
    course_code: Optional[str] = "CSHARP_CD"
    history: Optional[List[dict]] = []

def generate_embedding_vector(text: str) -> List[float]:
    """Tạo Vector Embedding 768d an toàn trên cả 2 SDK Google GenAI"""
    key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
    if not key:
        print("❌ LỖI RAG: Thiếu GEMINI_API_KEY trên môi trường Render!")
        return []

    # 1. Thử sinh vector bằng SDK v2 mới (google-genai)
    if genai_v2:
        for m_name in ["text-embedding-004", "models/text-embedding-004"]:
            try:
                client = genai_v2.Client(api_key=key, http_options={"api_version": "v1beta"})
                res = client.models.embed_content(model=m_name, contents=text)
                if hasattr(res, 'embedding') and hasattr(res.embedding, 'values'):
                    return [float(x) for x in res.embedding.values]
                elif hasattr(res, 'embeddings') and res.embeddings:
                    emb = res.embeddings[0] if isinstance(res.embeddings, list) and len(res.embeddings) > 0 else res.embeddings
                    if hasattr(emb, 'values'):
                        return [float(x) for x in emb.values]
            except Exception as e:
                print(f"⚠️ Lỗi SDK v2 embed ({m_name}): {e}")

    # 2. Thử sinh vector bằng SDK v1 legacy (google.generativeai)
    if genai_v1:
        for m_name in ["models/text-embedding-004", "text-embedding-004"]:
            try:
                genai_v1.configure(api_key=key)
                res = genai_v1.embed_content(model=m_name, content=text)
                if isinstance(res, dict) and 'embedding' in res:
                    return [float(x) for x in res['embedding']]
            except Exception as e:
                print(f"⚠️ Lỗi SDK v1 embed ({m_name}): {e}")

    return []

def retrieve_knowledge_context(question: str, course_code: str = "CSHARP_CD", top_k: int = 5):
    clean_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    TARGET_DIM = 768

    raw_vec = generate_embedding_vector(question)
    if not raw_vec:
        print("❌ LỖI RAG: Không thể sinh vector embedding cho câu hỏi!")
        return []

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
        user_query = (req.question or req.message or "").strip()
        course_code = req.course_code.strip().upper() if req.course_code else "CSHARP_CD"

        if not user_query:
            raise HTTPException(status_code=400, detail="Câu hỏi không được để rỗng")

        # 1. Tìm kiếm tri thức RAG
        context_chunks = retrieve_knowledge_context(user_query, course_code=course_code, top_k=5)
        print(f"🔍 [DEBUG API] Số đoạn tri thức tìm thấy cho '{user_query[:25]}...': {len(context_chunks)}")

        # 2. Chuẩn hóa nguồn trích dẫn khớp 100% với index.html (sources_used)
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

        key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
        reply_text = ""

        # Gọi mô hình LLM (gemini-1.5-flash chuẩn)
        if genai_v2 and key:
            try:
                client = genai_v2.Client(api_key=key)
                res = client.models.generate_content(model="gemini-1.5-flash", contents=socratic_prompt)
                reply_text = res.text if res and hasattr(res, 'text') else ""
            except Exception as e:
                print(f"⚠️ Lỗi genai_v2 LLM: {e}")

        if not reply_text and genai_v1 and key:
            try:
                genai_v1.configure(api_key=key)
                model = genai_v1.GenerativeModel("gemini-1.5-flash")
                res = model.generate_content(socratic_prompt)
                reply_text = res.text if res and hasattr(res, 'text') else ""
            except Exception as e:
                print(f"⚠️ Lỗi genai_v1 LLM: {e}")

        if not reply_text:
            reply_text = "⚠️ Không sinh được phản hồi AI. Vui lòng kiểm tra lại GEMINI_API_KEY trên Render."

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
