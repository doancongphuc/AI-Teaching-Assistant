import os
import sys
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from google import genai
from google.genai import types

# Tối ưu hiển thị Tiếng Việt trên Windows Terminal
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# -------------------------------------------------------------------
# 1. CẤU HÌNH THÔNG SỐ & KHỞI TẠO DỊCH VỤ
# -------------------------------------------------------------------
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 


# Khởi tạo Supabase Client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# 1. Đọc và làm sạch API Key từ biến môi trường
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")

if GEMINI_API_KEY:
    print(f"🔑 [SYSTEM INFO] GEMINI_API_KEY đã nạp thành công! Độ dài: {len(GEMINI_API_KEY)} ký tự (Bắt đầu với: {GEMINI_API_KEY[:6]}...)")
else:
    print("❌ [SYSTEM ERROR] GEMINI_API_KEY bị RỖNG hoặc KHÔNG TỒN TẠI trên môi trường Render!")

def get_gemini_client():
    """Khởi tạo Gemini Client an toàn, bắt buộc phải truyền API Key rõ ràng"""
    key = os.getenv("GEMINI_API_KEY", "").strip().strip('"').strip("'")
    if not key:
        return None
    try:
        return genai.Client(api_key=key)
    except Exception as e:
        print(f"⚠️ Lỗi khởi tạo genai.Client: {e}")
        return None

# 2. Hàm tìm kiếm RAG chuẩn hóa 768d an toàn
def retrieve_knowledge_context(question: str, course_code: str = "CSHARP_CD", top_k: int = 5):
    clean_course_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    TARGET_DIM = 768
    raw_vec = []

    client = get_gemini_client()
    if not client:
        print("❌ LỖI RAG: Không thể thực hiện RAG do thiếu GEMINI_API_KEY trên Render!")
        return []

    # 2. Tạo Vector Embedding bằng Client có API Key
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
                raw_vec = [float(x) for x in (emb.values if hasattr(emb, 'values') else emb)]
            elif hasattr(emb, 'values'):
                raw_vec = [float(x) for x in emb.values]
    except Exception as e:
        print(f"⚠️ Lỗi Gemini Embed API: {e}")
        return []

    if not raw_vec:
        print("❌ LỖI RAG: Vector embedding tạo ra bị rỗng!")
        return []

    # 3. Chuẩn hóa vector về đúng 768 chiều
    if len(raw_vec) >= TARGET_DIM:
        query_vector = [float(x) for x in raw_vec[:TARGET_DIM]]
    else:
        query_vector = [float(x) for x in raw_vec] + [0.0] * (TARGET_DIM - len(raw_vec))

    # 4. Truy vấn CSDL Supabase RPC
    try:
        rpc_res = supabase.rpc(
            "match_knowledge_vectors",
            {
                "query_embedding": query_vector,
                "match_threshold": 0.2,
                "match_count": top_k,
                "p_course_code": clean_course_code
            }
        ).execute()

        return rpc_res.data if rpc_res.data else []
    except Exception as e:
        print(f"❌ Lỗi Supabase RPC Query: {e}")
        return []

# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="AI Socratic Tutor - Vector RAG API",
    description="Backend Trợ lý AI Sư phạm Bối cảnh hóa kết hợp Vector Search (text-embedding-004)",
    version="2.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------------------------
# 2. ĐỊNH NGHĨA DATA MODELS (PYDANTIC)
# -------------------------------------------------------------------
class ChatRequest(BaseModel):
    question: str
    course_code: Optional[str] = "JAVA_CD"
    student_id: Optional[str] = "SV_DEMO"

class SourceItem(BaseModel):
    chapter_id: int
    section_title: str
    content: str
    source_file: str
    similarity: Optional[float] = 0.0

class ChatResponse(BaseModel):
    answer: str
    course_code: str
    sources_used: List[SourceItem]
    status: str = "success"

class SearchRequest(BaseModel):
    keyword: str
    course_code: Optional[str] = None

# -------------------------------------------------------------------
# 3. THUẬT TOÁN RETRIEVAL (VECTOR EMBEDDING + HYBRID FALLBACK)
# -------------------------------------------------------------------
def get_text_embedding(text: str) -> Optional[List[float]]:
    """Tạo Vector Embedding từ câu hỏi (Tự động thử các mô hình khả thi)"""
    if not ai_client:
        return None
    
    candidate_models = ["text-embedding-004", "models/text-embedding-004", "gemini-embedding-2", "embedding-001"]
    for m_name in candidate_models:
        try:
            response = ai_client.models.embed_content(
                model=m_name,
                contents=text
            )
            if hasattr(response, 'embedding') and hasattr(response.embedding, 'values'):
                return list(response.embedding.values)
            elif hasattr(response, 'embeddings'):
                if isinstance(response.embeddings, list) and len(response.embeddings) > 0:
                    emb = response.embeddings[0]
                    return list(emb.values) if hasattr(emb, 'values') else list(emb)
                elif hasattr(response.embeddings, 'values'):
                    return list(response.embeddings.values)
        except Exception:
            pass
            
    print("⚠️ Không thể tạo Vector Embedding với các mô hình trên.")
    return None

def retrieve_knowledge_context(question: str, course_code: str = "CSHARP_CD", top_k: int = 5):
    clean_course_code = course_code.strip().upper() if course_code else "CSHARP_CD"
    TARGET_DIM = 768
    raw_vec = []

    # 1. Tạo Vector Embedding (Mặc định 768d của Gemini text-embedding-004)
    if ai_client:
        try:
            res = ai_client.models.embed_content(
                model="text-embedding-004",
                contents=question
            )
            if hasattr(res, 'embedding') and hasattr(res.embedding, 'values'):
                raw_vec = [float(x) for x in res.embedding.values]
            elif hasattr(res, 'embeddings') and res.embeddings:
                emb = res.embeddings
                if isinstance(emb, list) and len(emb) > 0:
                    first = emb[0]
                    if hasattr(first, 'values'):
                        raw_vec = [float(x) for x in first.values]
                    elif isinstance(first, (list, tuple)):
                        raw_vec = [float(x) for x in first]
                elif hasattr(emb, 'values'):
                    raw_vec = [float(x) for x in emb.values]
        except Exception as e:
            print(f"⚠️ Lỗi GenAI Embed: {e}")

    # Fallback nếu dùng thư viện cũ (google-generativeai)
    if not raw_vec and 'genai_legacy' in globals():
        try:
            res = genai_legacy.embed_content(
                model="models/text-embedding-004",
                content=question
            )
            if isinstance(res, dict) and 'embedding' in res:
                raw_vec = [float(x) for x in res['embedding']]
        except Exception as e:
            print(f"⚠️ Lỗi genai_legacy: {e}")

    if not raw_vec:
        print("❌ LỖI: Không sinh được Vector Embedding cho câu hỏi!")
        return []

    # 2. Chuẩn hóa vector về đúng 768 chiều
    if len(raw_vec) >= TARGET_DIM:
        query_vector = [float(x) for x in raw_vec[:TARGET_DIM]]
    else:
        query_vector = [float(x) for x in raw_vec] + [0.0] * (TARGET_DIM - len(raw_vec))

    # 3. Truy vấn Supabase RPC
    try:
        rpc_res = supabase.rpc(
            "match_knowledge_vectors",
            {
                "query_embedding": query_vector,
                "match_threshold": 0.2,
                "match_count": top_k,
                "p_course_code": clean_course_code
            }
        ).execute()

        return rpc_res.data if rpc_res.data else []
    except Exception as e:
        print(f"❌ Lỗi Supabase RPC Query: {e}")
        return []

# -------------------------------------------------------------------
# 4. CHẾ BẢN CÂU TRẢ LỜI SƯ PHẠM (SOCRATIC GENERATION)
# -------------------------------------------------------------------
def generate_socratic_response(question: str, contexts: list, course_code: str) -> str:
    """Tạo câu trả lời sư phạm Socratic dựa trên tri thức đã truy xuất"""
    if not contexts:
        return (
            f"Thầy/Cô chưa tìm thấy thông tin trực tiếp về câu hỏi này trong giáo trình môn **{course_code}**. "
            "Em có thể nêu rõ hơn lỗi thực hành, mã lỗi compiler hoặc cú pháp đang gặp phải để Thầy/Cô hỗ trợ chi tiết hơn nhé!"
        )
    
    context_text = "\n\n".join([
        f"--- [Mục: {item['section_title']}] ---\n{item['content']}" 
        for item in contexts
    ])

    system_prompt = f"""
Bạn là Trợ lý AI Sư phạm (Contextual Socratic AI Tutor) hỗ trợ sinh viên học tập môn {course_code}.
Nhiệm vụ của bạn:
1. Dựa STRICTLY (hoàn toàn) vào ngữ cảnh tri thức được cung cấp bên dưới để giải đáp câu hỏi của sinh viên.
2. Áp dụng phương pháp Socratic:
   - Giải thích bản chất khái niệm / nguyên nhân gốc rễ gây ra lỗi.
   - Hướng dẫn sinh viên các bước kiểm tra và xử lý logic từng bước.
   - Tuyệt đối KHÔNG viết hộ 100% bài tập lớn, chỉ đưa ra các đoạn code mẫu (code snippet) ngắn gọn minh họa.
   - Kết thúc câu trả lời bằng một câu hỏi gợi mở để sinh viên tự suy luận hoặc chạy thử code.

[NGỮ CẢNH TRI THỨC ĐƯỢC TRUY XUẤT TỪ GIAO TRÌNH]:
{context_text}
"""

    if ai_client:
        # Vòng lặp thử các model khả thi (BỎ "models/")
        candidate_models = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
        for m_name in candidate_models:
            try:
                response = ai_client.models.generate_content(
                    model=m_name,
                    contents=f"{system_prompt}\n\n[CÂU HỎI CỦA SINH VIÊN]: {question}"
                )
                if response and response.text:
                    print(f"🎉 Đã sinh câu trả lời Socratic thành công qua mô hình: {m_name}")
                    return response.text
            except Exception as e:
                print(f"⚠️ Thử model {m_name} thất bại: {e}")

    # Chế độ Fallback nếu API gặp sự cố
    fallback_ans = f"**[Hướng dẫn Tri thức Môn {course_code}]**\n\n"
    for item in contexts:
        fallback_ans += f"📌 **{item['section_title']}**:\n{item['content']}\n\n"
    fallback_ans += "💡 *Em hãy kiểm tra lại cú pháp hoặc chạy thử trên môi trường thực hành xem đã đúng kết quả chưa nhé!*"
    return fallback_ans

# -------------------------------------------------------------------
# 5. ENDPOINTS
# -------------------------------------------------------------------
@app.get("/")
def root():
    return {"system": "Contextual Socratic AI Tutor RAG API", "status": "online"}

@app.get("/api/courses")
def get_courses():
    return {
        "courses": [
            {"code": "JAVA_CD", "name": "Lập trình Java (Khối Cao đẳng)"},
            {"code": "MYSQL_TC", "name": "Hệ quản trị CSDL MySQL (Khối Trung cấp)"}
        ]
    }

@app.post("/api/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Câu hỏi không được để trống")
    
    course_code = req.course_code or "JAVA_CD"
    retrieved_chunks = retrieve_knowledge_context(req.question, course_code=course_code)
    # ===================================================================
    # 🔻 CHÈN ĐOẠN LOG DEBUG VÀO ĐÚNG VỊ TRÍ NÀY (Nhớ thụt lề 4 dấu cách)
    # ===================================================================
    print(f"\n🔍 [DEBUG API] Tóm tắt kết quả tìm kiếm cho câu '{req.question[:30]}...':")
    print(f"   -> Số đoạn tri thức tìm thấy: {len(retrieved_chunks)}")
    for i, item in enumerate(retrieved_chunks, 1):
        print(f"      Top {i}: chapter_id={item.get('chapter_id')} (Kiểu {type(item.get('chapter_id'))}), section='{item.get('section_title')}', similarity={item.get('similarity')}")
    print("-" * 60)
    # ===================================================================

    answer_text = generate_socratic_response(req.question, retrieved_chunks, course_code)
    
    sources = [
        SourceItem(
            chapter_id=item.get("chapter_id", 0),
            section_title=item.get("section_title", "N/A"),
            content=item.get("content", "")[:150] + "...",
            source_file=item.get("metadata", {}).get("source", "Giáo trình môn học") if isinstance(item.get("metadata"), dict) else "Giáo trình môn học",
            similarity=round(item.get("similarity", 0.0), 3) if item.get("similarity") else 0.0
        ) for item in retrieved_chunks
    ]
    
    return ChatResponse(
        answer=answer_text,
        course_code=course_code,
        sources_used=sources
    )

if __name__ == "__main__":
    import uvicorn
    print("🚀 Đang khởi chạy FastAPI Server Vector RAG V2 tại [suspicious link removed] ...")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
