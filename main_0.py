import os
import sys
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from google import genai

# Tối ưu hiển thị Tiếng Việt trên Windows Terminal
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# -------------------------------------------------------------------
# 1. CẤU HÌNH THÔNG SỐ & KHỞI TẠO DỊCH VỤ
# -------------------------------------------------------------------
SUPABASE_URL = "[suspicious link removed]"
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 
GEMINI_API_KEY = "AQ.Ab8RN6K-ui2VOw10yosWWLk0RmnHZVfyD3zpCxaxFvfqkL6leQ"

# Khởi tạo Supabase Client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Khởi tạo Gemini Client
ai_client = None
if GEMINI_API_KEY and GEMINI_API_KEY.strip():
    ai_client = genai.Client(api_key=GEMINI_API_KEY)

# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="AI Socratic Tutor - Vector RAG API",
    description="Backend Trợ lý AI Sư phạm Bối cảnh hóa kết hợp Vector Search (text-embedding-004)",
    version="2.0.0"
)

# Cấu hình CORS mở rộng cho phép Web Chatbot kết nối mượt mà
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
    course_code: Optional[str] = "JAVA_CD"  # 'JAVA_CD' hoặc 'MYSQL_TC'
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
    """Tạo Vector Embedding 768 chiều từ câu hỏi bằng Gemini text-embedding-004"""
    if not ai_client:
        return None
    try:
        response = ai_client.models.embed_content(
            model="text-embedding-004",
            contents=text
        )
        return response.embeddings[0].values
    except Exception as e:
        print(f"⚠️ Lỗi sinh Vector Embedding: {e}")
        return None

def retrieve_knowledge_context(query_text: str, course_code: str, top_k: int = 3, min_similarity: float = 0.35) -> list:
    """
    Truy xuất tri thức bằng Vector Semantic Search qua Stored Procedure match_knowledge trên Supabase.
    Nếu không tìm thấy hoặc độ tương đồng thấp, chuyển sang Fallback Text Search.
    """
    # 1. THỬ NGHỊỆM VECTOR SEARCH
    query_vector = get_text_embedding(query_text)
    if query_vector:
        try:
            rpc_res = supabase.rpc("match_knowledge", {
                "query_embedding": query_vector,
                "match_count": top_k,
                "filter_course_code": course_code
            }).execute()
            
            if rpc_res.data:
                # Lọc theo ngưỡng tương đồng tối thiểu (Similarity Threshold)
                filtered_results = [
                    item for item in rpc_res.data 
                    if item.get("similarity", 0) >= min_similarity
                ]
                if filtered_results:
                    print(f"✅ [Vector Search] Tìm thấy {len(filtered_results)} đoạn tri thức phù hợp!")
                    return filtered_results
        except Exception as e:
            print(f"⚠️ Lỗi khi gọi RPC Vector Search: {e}")

    # 2. DỰ PHÒNG HYBRID TEXT SEARCH (Nếu Vector Search không ra kết quả)
    print("🔄 [Fallback] Chuyển sang tìm kiếm từ khóa dự phòng...")
    stop_words = {"cho", "tôi", "hỏi", "cách", "trong", "java", "mysql", "là", "gì", "như", "thế", "nào", "em", "thầy", "cô"}
    keywords = [w for w in query_text.lower().split() if w not in stop_words and len(w) > 1]
    
    query = supabase.table("knowledge_vectors").select("*").eq("course_code", course_code)
    
    if keywords:
        or_clauses = [f"section_title.ilike.%{kw}%" for kw in keywords] + [f"content.ilike.%{kw}%" for kw in keywords]
        query = query.or_(",".join(or_clauses))
        
    res = query.limit(top_k).execute()
    return res.data if res.data else []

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
    
    # Tổng hợp ngữ cảnh tri thức chuẩn hóa
    context_text = "\n\n".join([
        f"--- [Mục: {item['section_title']}] ---\n{item['content']}" 
        for item in contexts
    ])

    # Prompt thiết lập vai trò Trợ lý AI Sư phạm Socratic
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
        try:
            response = ai_client.models.generate_content(
                model="gemini-1.5-flash",
                contents=f"{system_prompt}\n\n[CÂU HỎI CỦA SINH VIÊN]: {question}"
            )
            return response.text
        except Exception as e:
            print(f"⚠️ Lỗi sinh phản hồi AI: {e}")

    # Chế độ Fallback khi không có AI Client
    fallback_ans = f"**[Hướng dẫn Tri thức Môn {course_code}]**\n\n"
    for item in contexts:
        fallback_ans += f"📌 **{item['section_title']}**:\n{item['content']}\n\n"
    fallback_ans += "💡 *Em hãy kiểm tra lại cú pháp hoặc chạy thử trên môi trường thực hành xem đã đúng kết quả chưa nhé!*"
    return fallback_ans

# -------------------------------------------------------------------
# 5. ĐỊNH NGHĨA CÁC API ENDPOINTS
# -------------------------------------------------------------------
@app.get("/")
def root():
    return {
        "system": "Contextual Socratic AI Tutor RAG API",
        "engine": "Gemini text-embedding-004 + Supabase pgvector",
        "status": "online",
        "docs": "/docs"
    }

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
    
    # 1. Retrieval: Vector Semantic Search
    retrieved_chunks = retrieve_knowledge_context(req.question, course_code=course_code)
    
    # 2. Generation: Sinh câu trả lời Socratic
    answer_text = generate_socratic_response(req.question, retrieved_chunks, course_code)
    
    # Format danh sách nguồn trích dẫn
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

@app.post("/api/search")
def search_endpoint(req: SearchRequest):
    results = retrieve_knowledge_context(req.keyword, course_code=req.course_code or "JAVA_CD")
    return {"keyword": req.keyword, "total": len(results), "data": results}

# -------------------------------------------------------------------
# 6. KHỞI CHẠY SERVER
# -------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    print("🚀 Đang khởi chạy FastAPI Server Vector RAG V2 tại http://127.0.0.1:8000 ...")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
