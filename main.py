import math
import os
import traceback
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel
from supabase import Client, create_client

TARGET_DIM = 768
EMBED_MODEL = "gemini-embedding-001"
LLM_MODEL = "gemini-1.5-flash"

app = FastAPI(title="AI Teaching Assistant Socratic API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")

supabase: Optional[Client] = (
    create_client(SUPABASE_URL, SUPABASE_KEY)
    if (SUPABASE_URL and SUPABASE_KEY)
    else None
)
genai_client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


class ChatRequest(BaseModel):
    question: Optional[str] = None
    message: Optional[str] = None
    course_code: Optional[str] = "CSHARP_CD"
    history: Optional[List[dict]] = []


def normalize_l2(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum(x * x for x in vec))
    return [x / norm for x in vec] if norm > 0 else vec


def generate_embedding_vector(text: str) -> List[float]:
    if not genai_client:
        print("❌ LỖI RAG: Thiếu GEMINI_API_KEY trên môi trường Render!")
        return []

    try:
        res = genai_client.models.embed_content(
            model=EMBED_MODEL,
            contents=text,
            config=types.EmbedContentConfig(output_dimensionality=TARGET_DIM),
        )
        if res.embeddings and res.embeddings[0].values:
            raw_vec = [float(x) for x in res.embeddings[0].values]
            return normalize_l2(raw_vec)
    except Exception as e:
        print(f"⚠️ Lỗi embed ({EMBED_MODEL}): {e}")

    return []


def retrieve_knowledge_context(
    question: str, course_code: str = "CSHARP_CD", top_k: int = 5
):
    clean_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    query_vector = generate_embedding_vector(question)
    if not query_vector or len(query_vector) != TARGET_DIM:
        print("❌ LỖI RAG: Không thể sinh vector embedding 768 chiều!")
        return []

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
                "p_course_code": clean_code,
            },
        ).execute()
        return rpc_res.data if rpc_res.data else []
    except Exception as e:
        print(f"❌ Lỗi Supabase RPC Query: {e}")
        return []


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        user_query = (req.question or req.message or "").strip()
        course_code = (
            req.course_code.strip().upper() if req.course_code else "CSHARP_CD"
        )

        if not user_query:
            raise HTTPException(
                status_code=400, detail="Câu hỏi không được để rỗng"
            )

        context_chunks = retrieve_knowledge_context(
            user_query, course_code=course_code, top_k=5
        )
        print(
            f"🔍 [DEBUG API] Số đoạn tri thức tìm thấy cho"
            f" '{user_query[:25]}...': {len(context_chunks)}"
        )

        sources_used = []
        for c in context_chunks:
            meta = (
                c.get("metadata", {})
                if isinstance(c.get("metadata"), dict)
                else {}
            )
            src_file = (
                meta.get("source")
                or meta.get("source_file")
                or c.get("source_file")
                or "Giáo trình"
            )
            sources_used.append({
                "chapter_id": c.get("chapter_id", 1),
                "section_title": c.get("section_title", "Bài giảng"),
                "source_file": src_file,
            })

        if context_chunks:
            context_str = "\n\n".join([
                f"--- [Trích từ {c.get('section_title', 'Bài giảng')} -"
                f" Chương {c.get('chapter_id', '?')}]"
                f" ---\n{c.get('content', '')}"
                for c in context_chunks
            ])
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Dựa vào tri thức bài giảng sau đây:
{context_str}

Câu hỏi của sinh viên: "{user_query}"

HƯỚNG DẪN TRẢ LỜI SƯ PHẠM (SOCRATIC):
1. Giải thích ngắn gọn khái niệm trọng tâm.
2. Trích dẫn rõ tên Chương/Mục giáo trình đã cung cấp.
3. Đặt 1 câu hỏi gợi mở hoặc bài tập thực hành nhỏ để sinh viên tự khắc sâu kiến thức."""
        else:
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Hiện chưa tìm thấy đoạn giáo trình trực tiếp cho câu hỏi: "{user_query}".
Hãy phản hồi lịch sự, giải thích ngắn gọn theo kiến thức chuẩn của môn {course_code} và nhắc sinh viên cung cấp thêm thông tin chi tiết hoặc kiểm tra lại tên bài học."""

        reply_text = ""
        if genai_client:
            try:
                res = genai_client.models.generate_content(
                    model=LLM_MODEL, contents=socratic_prompt
                )
                reply_text = res.text or ""
            except Exception as e:
                print(f"⚠️ Lỗi genai LLM: {e}")

        if not reply_text:
            reply_text = (
                "⚠️ Không sinh được phản hồi AI. Vui lòng kiểm tra lại"
                " GEMINI_API_KEY trên Render."
            )

        return {"answer": reply_text, "sources_used": sources_used}

    except HTTPException:
        raise
    except Exception as err:
        print("❌ [CRITICAL ERROR IN /api/chat]:")
        traceback.print_exc()
        return {
            "answer": f"⚠️ Đã xảy ra lỗi xử lý trên hệ thống: {str(err)}",
            "sources_used": [],
        }
