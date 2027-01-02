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

APP_VERSION = "2.2-gemini-2.5-flash"
TARGET_DIM = int(os.getenv("TARGET_DIM", "768"))
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001").strip()
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash").strip()
MAX_HISTORY_TURNS = 10

app = FastAPI(title="AI Teaching Assistant Socratic API", version=APP_VERSION)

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

supabase: Optional[Client] = None
if SUPABASE_URL and SUPABASE_KEY:
    try:
        supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
        print("Da ket noi Supabase Cloud!")
    except Exception as exc:
        print(f"Loi ket noi Supabase: {exc}")

genai_client: Optional[genai.Client] = (
    genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None
)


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
        print("LOI RAG: Thieu GEMINI_API_KEY tren moi truong Render!")
        return []

    try:
        res = genai_client.models.embed_content(
            model=EMBED_MODEL,
            contents=text,
            config=types.EmbedContentConfig(output_dimensionality=TARGET_DIM),
        )
        if res.embeddings and res.embeddings[0].values:
            raw_vec = [float(x) for x in res.embeddings[0].values]
            if len(raw_vec) == TARGET_DIM:
                return normalize_l2(raw_vec)
            print(f"LOI RAG: So chieu tra ve ({len(raw_vec)}) khac {TARGET_DIM}!")
    except Exception as exc:
        print(f"Loi embed ({EMBED_MODEL}): {exc}")

    return []


def retrieve_knowledge_context(
    question: str, course_code: str = "CSHARP_CD", top_k: int = 5
):
    clean_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    query_vector = generate_embedding_vector(question)
    if not query_vector:
        print(f"LOI RAG: Khong the sinh vector embedding {TARGET_DIM} chieu!")
        return []

    if not supabase:
        print("LOI RAG: Chua ket noi Supabase!")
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
    except Exception as exc:
        print(f"Loi Supabase RPC Query: {exc}")
        return []


def format_history(history: Optional[List[dict]]) -> str:
    if not history:
        return ""
    lines = []
    for item in history[-MAX_HISTORY_TURNS:]:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role", "user")).strip().lower()
        content = str(item.get("content") or item.get("text") or "").strip()
        if not content:
            continue
        label = "Sinh vien" if role == "user" else "AI Tutor"
        lines.append(f"{label}: {content}")
    return "\n".join(lines)


@app.get("/")
def read_root():
    return {
        "status": "ok",
        "version": APP_VERSION,
        "embed_model": EMBED_MODEL,
        "llm_model": LLM_MODEL,
        "target_dim": TARGET_DIM,
        "gemini_configured": bool(genai_client),
        "supabase_configured": bool(supabase),
    }


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    try:
        user_query = (req.question or req.message or "").strip()
        course_code = (
            req.course_code.strip().upper() if req.course_code else "CSHARP_CD"
        )

        if not user_query:
            raise HTTPException(
                status_code=400, detail="Cau hoi khong duoc de rong"
            )

        context_chunks = retrieve_knowledge_context(
            user_query, course_code=course_code, top_k=5
        )
        print(
            f"[DEBUG API] So doan tri thuc tim thay cho"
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
            sources_used.append(
                {
                    "chapter_id": c.get("chapter_id", 1),
                    "section_title": c.get("section_title", "Bài giảng"),
                    "source_file": src_file,
                }
            )

        history_str = format_history(req.history)
        history_block = (
            f"\nLịch sử trao đổi gần đây:\n{history_str}\n"
            if history_str
            else ""
        )

        if context_chunks:
            context_str = "\n\n".join(
                [
                    f"--- [Trích từ {c.get('section_title', 'Bài giảng')} -"
                    f" Chương {c.get('chapter_id', '?')}]"
                    f" ---\n{c.get('content', '')}"
                    for c in context_chunks
                ]
            )
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
Dựa vào tri thức bài giảng sau đây:
{context_str}
{history_block}
Câu hỏi của sinh viên: "{user_query}"

HƯỚNG DẪN TRẢ LỜI SƯ PHẠM (SOCRATIC):
1. Giải thích ngắn gọn khái niệm trọng tâm.
2. Trích dẫn rõ tên Chương/Mục giáo trình đã cung cấp.
3. Đặt 1 câu hỏi gợi mở hoặc bài tập thực hành nhỏ để sinh viên tự khắc sâu kiến thức."""
        else:
            socratic_prompt = f"""Bạn là AI Tutor Sư phạm hỗ trợ môn học [{course_code}].
{history_block}
Hiện chưa tìm thấy đoạn giáo trình trực tiếp cho câu hỏi: "{user_query}".
Hãy phản hồi lịch sự, giải thích ngắn gọn theo kiến thức chuẩn của môn {course_code} và nhắc sinh viên cung cấp thêm thông tin chi tiết hoặc kiểm tra lại tên bài học."""

        reply_text = ""
        if genai_client:
            try:
                res = genai_client.models.generate_content(
                    model=LLM_MODEL, contents=socratic_prompt
                )
                reply_text = res.text or ""
            except Exception as exc:
                print(f"Loi genai LLM ({LLM_MODEL}): {exc}")

        if not reply_text:
            reply_text = (
                "Không sinh được phản hồi AI. Vui lòng kiểm tra lại"
                " GEMINI_API_KEY trên Render."
            )

        return {"answer": reply_text, "sources_used": sources_used}

    except HTTPException:
        raise
    except Exception as err:
        print("[CRITICAL ERROR IN /api/chat]:")
        traceback.print_exc()
        return {
            "answer": f"Đã xảy ra lỗi xử lý trên hệ thống: {str(err)}",
            "sources_used": [],
        }
