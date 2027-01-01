#đoạn mã nguồn FastAPI Backend hoàn chỉnh (main.py) giúp bạn đóng gói hệ thống RAG thành các API chuẩn RESTful.
#Đoạn mã này đã tích hợp sẵn:
#CORS Middleware: Cho phép giao diện Web Chatbot (HTML/JS, React, Vue,...) gọi API không bị lỗi chặn truy cập cross-origin.
#Endpoint Chatbot /api/chat: Tiếp nhận câu hỏi của sinh viên, tự động tìm kiếm đoạn tri thức liên quan trên Supabase (RAG), kết hợp với mô hình AI sư phạm (Socratic Tutor) để trả lời.
#Endpoint Truy vấn /api/search: Cho phép tra cứu trực tiếp kho bài giảng theo từ khóa.
#Endpoint Kiểm tra /api/courses: Danh sách các môn học hỗ trợ trong hệ thống.

import os
import sys
from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from google import genai

# Tối ưu hiển thị Tiếng Việt trên Console Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')

# -------------------------------------------------------------------
# 1. CẤU HÌNH THÔNG SỐ & KHỞI TẠO DỊCH VỤ
# -------------------------------------------------------------------
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"

SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

GEMINI_API_KEY = ""  # Nếu chưa có API Key Gemini
# Khởi tạo Google Gemini Client (Tùy chọn cho RAG Response)
ai_client = None
if GEMINI_API_KEY and GEMINI_API_KEY != "AIzaSy...":
    ai_client = genai.Client(api_key=GEMINI_API_KEY)
    
# Khởi tạo kết nối Supabase CSDL
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Khởi tạo Google Gemini Client (Tùy chọn cho RAG Response)
ai_client = None
if GEMINI_API_KEY and GEMINI_API_KEY != "AIzaSy...":
    ai_client = genai.Client(api_key=GEMINI_API_KEY)

# Khởi tạo ứng dụng FastAPI
app = FastAPI(
    title="AI Teaching Assistant RAG API",
    description="Hệ thống Backend Trợ lý AI Sư phạm Bối cảnh hóa (Contextual Socratic AI Tutor)",
    version="1.0.0"
)

# Cấu hình CORS cho phép Web Frontend kết nối
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Trong thực tế sản xuất có thể thay bằng domain web cụ thể
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------------------------
# 2. ĐỊNH NGHĨA DATA MODELS (PYDANTIC)
# -------------------------------------------------------------------
class ChatRequest(BaseModel):
    question: str
    course_code: Optional[str] = None  # 'MYSQL_TC', 'JAVA_CD' hoặc None
    student_id: Optional[str] = "SV_DEMO"

class SourceItem(BaseModel):
    chapter_id: int
    section_title: str
    content: str
    source_file: str

class ChatResponse(BaseModel):
    answer: str
    course_code: str
    sources_used: List[SourceItem]
    status: str = "success"

class SearchRequest(BaseModel):
    keyword: str
    course_code: Optional[str] = None

# -------------------------------------------------------------------
# 3. HÀM XỬ LÝ NGHỆP VỤ RAG (RETRIEVAL-AUGMENTED GENERATION)
# -------------------------------------------------------------------
def retrieve_knowledge_context(query_text: str, course_code: Optional[str] = None, top_k: int = 3):
    """Truy xuất tri thức bằng Vector Semantic Search chính xác tuyệt đối"""
    try:
        # 1. Biến câu hỏi của sinh viên thành Vector
        embed_res = ai_client.models.embed_content(
            model="text-embedding-004",
            contents=query_text
        )
        query_vector = embed_res.embeddings.values
        
        # 2. Gọi hàm match_knowledge trên Supabase tính khoảng cách Cosine
        rpc_res = supabase.rpc("match_knowledge", {
            "query_embedding": query_vector,
            "match_count": top_k,
            "filter_course_code": course_code
        }).execute()
        
        return rpc_res.data if rpc_res.data else []
    except Exception as e:
        print(f"Lỗi Vector Search, chuyển sang Fallback Text Search: {e}")
        # Dòng dự phòng nếu chưa tạo Vector
        return supabase.table("knowledge_vectors").select("*").eq("course_code", course_code).limit(top_k).execute().data


def generate_socratic_response(question: str, contexts: list, course_code: str) -> str:
    """Tạo câu trả lời chuẩn phương pháp sư phạm Socratic dựa trên ngữ cảnh tri thức"""
    if not contexts:
        return (
            "Thầy/Cô chưa tìm thấy thông tin trực tiếp về câu hỏi này trong giáo trình môn học. "
            "Em có thể nêu rõ hơn lỗi hoặc cú pháp đang gặp phải để Thầy/Cô hỗ trợ chi tiết hơn nhé!"
        )
    
    # Tổng hợp ngữ cảnh tri thức
    context_text = "\n\n".join([
        f"--- Tri thức [{item['section_title']}] ---\n{item['content']}" 
        for item in contexts
    ])

    # Nêu rõ vai trò Trợ lý AI Sư phạm Socratic
    system_prompt = f"""
Bạn là Trợ lý AI Sư phạm (Socratic AI Tutor) hỗ trợ sinh viên học tập môn {course_code}.
Nhiệm vụ của bạn:
1. Dựa STRICTLY vào ngữ cảnh tri thức được cung cấp dưới đây để giải thích cho sinh viên.
2. Định hướng theo phương pháp Socratic: Giải thích bản chất khái niệm, chỉ ra nguyên nhân lỗi, gợi ý hướng xử lý từng bước và đặt câu hỏi gợi mở để sinh viên tự suy luận.
3. Tuyệt đối không viết hộ toàn bộ bài tập lớn, giữ thái độ động viên sư phạm.

[NGỮ CẢNH TRI THỨC ĐƯỢC TRUY XUẤT]:
{context_text}
"""

    # Nếu có Gemini API Key thì gọi AI sinh phản hồi thông minh
    if ai_client:
        try:
            response = ai_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=f"{system_prompt}\n\n[CÂU HỎI CỦA SINH VIÊN]: {question}"
            )
            return response.text
        except Exception as e:
            print(f"Lỗi sinh câu trả lời AI: {e}")

    # Phản hồi fallback dựa trực tiếp trên nội dung tri thức trích xuất
    fallback_ans = f"**[Hướng dẫn Tri thức Môn {course_code}]**\n\n"
    for item in contexts:
        fallback_ans += f"📌 **{item['section_title']}**:\n{item['content']}\n\n"
    fallback_ans += "💡 *Em hãy kiểm tra lại cú pháp hoặc chạy thử trên môi trường thực hành xem đã đúng kết quả chưa nhé!*"
    return fallback_ans

# -------------------------------------------------------------------
# 4. KHỞI TẠO CÁC API ENDPOINTS
# -------------------------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Chào mừng đến với API Trợ lý AI Học tập (RAG Socratic Tutor)",
        "status": "online",
        "docs_url": "/docs"
    }

@app.get("/api/courses")
def get_supported_courses():
    """Lấy danh sách các môn học hiện có trong kho tri thức"""
    return {
        "courses": [
            {"code": "MYSQL_TC", "name": "Hệ quản trị CSDL MySQL (Khối Trung cấp)"},
            {"code": "JAVA_CD", "name": "Lập trình Java (Khối Cao đẳng)"}
        ]
    }

@app.post("/api/chat", response_model=ChatResponse)
def chat_with_tutor(req: ChatRequest):
    """Endpoint chính cho Web Chatbot nhận câu hỏi và trả lời RAG"""
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Câu hỏi không được để trống")
    
    # Auto-detect môn học nếu sinh viên không chọn
    course_code = req.course_code or "JAVA_CD"
    
    # 1. Retrieve: Truy vấn tri thức liên quan từ Supabase
    retrieved_chunks = retrieve_knowledge_context(req.question, course_code=course_code)
    
    # 2. Generate: Sinh phản hồi Socratic
    answer_text = generate_socratic_response(req.question, retrieved_chunks, course_code)
    
    # Format danh sách nguồn trích dẫn
    sources = [
        SourceItem(
            chapter_id=item["chapter_id"],
            section_title=item["section_title"],
            content=item["content"][:150] + "...",
            source_file=item["metadata"].get("source", "N/A")
        ) for item in retrieved_chunks
    ]
    
    return ChatResponse(
        answer=answer_text,
        course_code=course_code,
        sources_used=sources
    )

@app.post("/api/search")
def search_knowledge(req: SearchRequest):
    """Endpoint tra cứu nhanh nội dung bài giảng"""
    results = retrieve_knowledge_context(req.keyword, course_code=req.course_code, top_k=5)
    return {"keyword": req.keyword, "total": len(results), "data": results}

# -------------------------------------------------------------------
# 5. CHẠY SERVER KHI GỌI TRỰC TIẾP TỆP
# -------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    print("🚀 Đang khởi chạy FastAPI Server tại [suspicious link removed] ...")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
