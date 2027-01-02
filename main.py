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
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

# Mã Gemini API Key chính thức từ api_key.jpg:
GEMINI_API_KEY = "AQ.Ab8RN6K-ui2VOw10yosWWLk0RmnHZVfyD3zpCxaxFvfqkL6leQ"

# Khởi tạo Supabase Client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Khởi tạo Gemini Client
ai_client = None
if GEMINI_API_KEY and GEMINI_API_KEY.strip():
    ai_client = genai.Client(
        api_key=GEMINI_API_KEY,
        http_options={"api_version": "v1beta"}
    )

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

def retrieve_knowledge_context(query_text: str, course_code: str, top_k: int = 3) -> list:
    """Truy xuất tri thức bằng Vector Search kết hợp Fallback Tìm kiếm từ khóa chuẩn xác theo môn học"""
    query_vector = get_text_embedding(query_text)
    
    # 1. Thử Vector Search (Strict & Broad)
    if query_vector:
        # Lớp 1: Strict theo course_code
        try:
            rpc_res = supabase.rpc("match_knowledge", {
                "query_embedding": query_vector,
                "match_count": top_k,
                "filter_course_code": course_code
            }).execute()
            if rpc_res.data and len(rpc_res.data) > 0:
                print(f"✅ [Vector Search - Strict] Tìm thấy {len(rpc_res.data)} đoạn cho {course_code}")
                return rpc_res.data
        except Exception as e:
            print(f"⚠️ Lỗi RPC Strict: {e}")

        # Lớp 2: Broad (Không lọc course_code)
        try:
            rpc_res_broad = supabase.rpc("match_knowledge", {
                "query_embedding": query_vector,
                "match_count": top_k,
                "filter_course_code": None
            }).execute()
            if rpc_res_broad.data and len(rpc_res_broad.data) > 0:
                print(f"✅ [Vector Search - Broad] Tìm thấy {len(rpc_res_broad.data)} đoạn tri thức mở rộng")
                return rpc_res_broad.data
        except Exception as e:
            print(f"⚠️ Lỗi RPC Broad: {e}")

    # 2. Lớp 3: Fallback Tìm kiếm Từ khóa Thông minh (Smart Keyword Search)
    print("🔄 [Fallback Keyword Search] Đang thực hiện tìm kiếm từ khóa trong CSDL...")
    try:
        stop_words = {"cho", "tôi", "hỏi", "cách", "trong", "java", "mysql", "là", "gì", "như", "thế", "nào", "em", "thầy", "cô", "bằng", "với", "và", "để"}
        words = [w.strip() for w in query_text.lower().replace('/', ' ').replace('&', ' ').split() if w.strip() not in stop_words and len(w.strip()) > 1]
        
        tech_keywords = [w for w in words if w in ["scanner", "class", "object", "jframe", "jtable", "swing", "jdbc", "dao", "join", "grant", "mysqldump", "index", "1046", "error", "gui", "lặp", "for", "while"]]
        search_words = tech_keywords if tech_keywords else words[:3]
        
        if search_words:
            # Lọc theo từ khóa + đúng môn học (course_code)
            or_clauses = [f"section_title.ilike.%{kw}%" for kw in search_words] + [f"content.ilike.%{kw}%" for kw in search_words]
            res = supabase.table("knowledge_vectors").select("*").eq("course_code", course_code).or_(",".join(or_clauses)).limit(top_k).execute()
            if res.data and len(res.data) > 0:
                print(f"✅ [Fallback Keyword Search] Tìm thấy {len(res.data)} đoạn theo từ khóa cho {course_code}")
                return res.data
                
            # Lọc theo từ khóa (mở rộng không lọc course_code)
            res_broad = supabase.table("knowledge_vectors").select("*").or_(",".join(or_clauses)).limit(top_k).execute()
            if res_broad.data and len(res_broad.data) > 0:
                print(f"✅ [Fallback Keyword Search - Broad] Tìm thấy {len(res_broad.data)} đoạn theo từ khóa mở rộng")
                return res_broad.data
    except Exception as e:
        print(f"⚠️ Lỗi Fallback Keyword Search: {e}")

    # 3. Lớp 4: Lấy dữ liệu mặc định đúng theo môn học (Không bao giờ lấy nhầm môn)
    try:
        res_default = supabase.table("knowledge_vectors").select("*").eq("course_code", course_code).limit(top_k).execute()
        return res_default.data if res_default.data else []
    except Exception as e:
        print(f"⚠️ Lỗi Default Search: {e}")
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
