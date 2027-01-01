"""
SCRIPT NẠP TRI THỨC VÀ EMBEDDING VẬN HÀNH RAG CHO MÔN LẬP TRÌNH C# (CSHARP_CD) - V3 (STANDALONE)
Dự án NCKH 2026-2027: Trợ lý AI Sư phạm Bối cảnh hóa (Contextual Socratic AI Tutor)
"""

import os
import sys
import time
from typing import List, Dict, Any

try:
    from supabase import create_client, Client
except ImportError:
    print("[ERROR] Chua cai dat supabase-py. Vui long chay: pip install supabase")
    sys.exit(1)

try:
    from google import genai
except ImportError:
    try:
        import google.generativeai as genai_legacy
        genai = None
    except ImportError:
        print("[ERROR] Chua cai dat google-genai. Vui long chay: pip install google-genai")
        sys.exit(1)

SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

GEMINI_API_KEY = "AQ.Ab8RN6K-ui2VOw10yosWWLk0RmnHZVfyD3zpCxaxFvfqkL6leQ"

#GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-gemini-api-key")

COURSE_CODE = "CSHARP_CD"
EMBEDDING_MODELS = ["gemini-embedding-2", "text-embedding-004", "embedding-001"]

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

ai_client = None
if genai and GEMINI_API_KEY and "your-gemini" not in GEMINI_API_KEY:
    try:
        ai_client = genai.Client(api_key=GEMINI_API_KEY)
    except Exception as e:
        print(f"[WARN] Loi khoi tao genai.Client: {e}")
        ai_client = None
elif GEMINI_API_KEY and "your-gemini" not in GEMINI_API_KEY:
    try:
        genai_legacy.configure(api_key=GEMINI_API_KEY)
    except Exception:
        pass


def generate_embedding(text: str) -> List[float]:
    for model_name in EMBEDDING_MODELS:
        try:
            if ai_client:
                try:
                    response = ai_client.models.embed_content(
                        model=model_name,
                        contents=text,
                        config={'output_dimensionality': 1536}
                    )
                except Exception:
                    response = ai_client.models.embed_content(
                        model=model_name,
                        contents=text
                    )
                
                if hasattr(response, 'embedding') and hasattr(response.embedding, 'values'):
                    vec = list(response.embedding.values)
                    return vec[:1536]
                elif hasattr(response, 'embeddings'):
                    emb = response.embeddings
                    if hasattr(emb, 'values'):
                        vec = list(emb.values)
                        return vec[:1536]
                    elif isinstance(emb, list) and len(emb) > 0:
                        first = emb[0]
                        vec = list(first.values) if hasattr(first, 'values') else list(first)
                        return vec[:1536]
            else:
                res = genai_legacy.embed_content(
                    model=model_name if model_name.startswith("models/") else f"models/{model_name}",
                    content=text
                )
                if isinstance(res, dict) and 'embedding' in res:
                    vec = res['embedding']
                    return vec[:1536]
        except Exception as ex:
            continue
            
    print("[ERROR] Khong sinh duoc Vector Embedding voi cac mo hinh Gemini.")
    return []


CSHARP_KNOWLEDGE_CHUNKS = [
    # --- CHƯƠNG 1 ---
    {
        "chapter_id": 1,
        "section_title": "1.1 Tổng quan ngôn ngữ C# và Nền tảng .NET Framework",
        "topic_type": "concept",
        "content": "Ngôn ngữ C# là ngôn ngữ lập trình hướng đối tượng hiện đại do Microsoft phát triển, chạy trên nền tảng .NET Framework / .NET Core. Mã nguồn C# sau khi biên dịch bằng csc sẽ tạo ra tệp trung gian CIL (Common Intermediate Language) / MSIL và được quản lý bởi CLR (Common Language Runtime). C# có cú pháp chặt chẽ, hỗ trợ quản lý bộ nhớ tự động thông qua cơ chế gom rác Garbage Collection (GC).",
        "metadata": {"source": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter": 1}
    },
    {
        "chapter_id": 1,
        "section_title": "1.2 Nhập xuất dữ liệu và Ép kiểu an toàn với TryParse",
        "topic_type": "syntax",
        "content": "Trong C# Console, nhập xuất dữ liệu sử dụng Console.ReadLine() và Console.WriteLine(). Để chuyển đổi kiểu dữ liệu từ chuỗi văn bản sang số nguyên hoặc số thực một cách an toàn, tránh ngoại lệ FormatException, C# cung cấp phương thức int.TryParse(str, out result) hoặc double.TryParse(str, out result). Phương thức trả về giá trị boolean (true/false) cho biết chuyển đổi thành công hay thất bại. Ép kiểu Convert.ToInt32() có thể ném ra lỗi nếu chuỗi rỗng.",
        "metadata": {"source": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter": 1}
    },
    {
        "chapter_id": 1,
        "section_title": "1.3 Vòng lặp foreach và Thao tác trên Mảng 1 chiều",
        "topic_type": "syntax",
        "content": "C# hỗ trợ cấu trúc vòng lặp foreach (var item in collection) giúp duyệt qua từng phần tử của mảng hoặc tập hợp một cách ngắn gọn và an toàn mà không cần quản lý chỉ số mảng. Khi làm việc với mảng 1 chiều T[], chỉ số mảng bắt đầu từ 0 đến array.Length - 1. Nếu truy cập ngoài phạm vi này, hệ thống sẽ ném ra ngoại lệ IndexOutOfRangeException.",
        "metadata": {"source": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter": 1}
    },

    # --- CHƯƠNG 2 ---
    {
        "chapter_id": 2,
        "section_title": "2.1 Lớp Class, Đối tượng Object và Thuộc tính Property",
        "topic_type": "oop",
        "content": "Trong C#, Lớp (Class) là khuôn mẫu đóng gói dữ liệu (fields) và hành vi (methods). Thuộc tính (Property) sử dụng cú pháp Auto-implemented Properties { get; set; } để đóng gói thông tin an toàn. Khởi tạo đối tượng sử dụng từ khóa new kết hợp với Constructor. Từ khóa this đại diện cho thể hiện hiện tại của đối tượng trong lớp.",
        "metadata": {"source": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter": 2}
    },
    {
        "chapter_id": 2,
        "section_title": "2.2 Kế thừa, Từ khóa base và Đa hình virtual / override",
        "topic_type": "oop",
        "content": "C# hỗ trợ đơn kế thừa lớp bằng dấu hai chấm (:). Lớp con gọi Constructor hoặc phương thức của lớp cha thông qua từ khóa base. Để thực hiện đa hình (Polymorphism), phương thức ở lớp cha phải khai báo từ khóa virtual, và phương thức ở lớp con muốn ghi đè phải sử dụng từ khóa override với đúng chữ ký hàm.",
        "metadata": {"source": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter": 2}
    },
    {
        "chapter_id": 2,
        "section_title": "2.3 Giao diện Interface và Lớp trừu tượng Abstract Class",
        "topic_type": "oop",
        "content": "Lớp trừu tượng (abstract class) chứa phương thức abstract không có thân hàm và không thể khởi tạo trực tiếp. Interface trong C# chỉ chứa chữ ký phương thức/thuộc tính mà không chứa phần triển khai (mặc định), cho phép một lớp thực thi (implement) nhiều Interface để mô phỏng đa kế thừa.",
        "metadata": {"source": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter": 2}
    },

    # --- CHƯƠNG 3 ---
    {
        "chapter_id": 3,
        "section_title": "3.1 Lập trình Giao diện Windows Forms cơ bản",
        "topic_type": "gui",
        "content": "Windows Forms (WinForms) là công cụ thiết kế giao diện Desktop trên C#. Các Controls cơ bản gồm Form, Label, TextBox, Button, ComboBox, RadioButton. Sự kiện Click của Button được xử lý thông qua Event Handler. Dữ liệu từ TextBox được lấy qua thuộc tính txtInput.Text.",
        "metadata": {"source": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter": 3}
    },
    {
        "chapter_id": 3,
        "section_title": "3.2 Hiển thị dữ liệu và Xử lý sự kiện CellClick DataGridView",
        "topic_type": "gui",
        "content": "Control DataGridView dùng để hiển thị dữ liệu dạng bảng trong WinForms. Khi người dùng nhấp vào một dòng trên DataGridView, sự kiện CellClick được kích hoạt. Lấy dữ liệu dòng hiện tại qua dgvData.Rows[e.RowIndex].Cells['ColName'].Value.ToString() để hiển thị ngược lên các TextBox chỉnh sửa.",
        "metadata": {"source": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter": 3}
    },
    {
        "chapter_id": 3,
        "section_title": "3.3 Kiểm tra Ràng buộc Dữ liệu Validation trên Controls WinForms",
        "topic_type": "validation",
        "content": "Validation kiểm tra ràng buộc dữ liệu đầu vào trên WinForms Controls trước khi xử lý. Cần kiểm tra rỗng string.IsNullOrWhiteSpace(txt.Text), kiểm tra ComboBox cbo.SelectedIndex >= 0, dùng int.TryParse() kiểm tra số hợp lệ, và hiển thị thông báo bằng MessageBox.Show('Thông báo', 'Tiêu đề', MessageBoxButtons.OK, MessageBoxIcon.Warning).",
        "metadata": {"source": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter": 3}
    },

    # --- CHƯƠNG 4 ---
    {
        "chapter_id": 4,
        "section_title": "4.1 Kết nối CSDL SQL Server với ADO.NET qua SqlConnection và SqlCommand",
        "topic_type": "ado_net",
        "content": "ADO.NET kết nối SQL Server thông qua Microsoft.Data.SqlClient. Đối tượng SqlConnection quản lý chuỗi kết nối ConnectionString. Đối tượng SqlCommand thực thi câu lệnh SQL (ExecuteNonQuery cho INSERT/UPDATE/DELETE, ExecuteScalar cho giá trị đơn, ExecuteReader cho đọc dữ liệu).",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    },
    {
        "chapter_id": 4,
        "section_title": "4.2 Phòng chống SQL Injection với Tham số SqlParameter trong ADO.NET",
        "topic_type": "ado_net",
        "content": "Để bảo mật ứng dụng và chống lại nguy cơ tấn công SQL Injection, tuyệt đối không nối chuỗi trực tiếp câu lệnh SQL từ TextBox. ADO.NET bắt buộc sử dụng tham số SqlParameter bằng cú pháp cmd.Parameters.AddWithValue('@MaSV', txtMaSV.Text). Kỹ thuật này giúp SQL Server xử lý tham số đúng kiểu dữ liệu và vô hiệu hóa các chuỗi độc hại.",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    },
    {
        "chapter_id": 4,
        "section_title": "4.3 Đọc dữ liệu luồng SqlDataReader và Mô hình Ngắt kết nối SqlDataAdapter / DataTable",
        "topic_type": "ado_net",
        "content": "SqlDataReader cung cấp cơ chế đọc dữ liệu một chiều, chỉ tiến (read-only, forward-only) với tốc độ cao bằng vòng lặp while(reader.Read()). Mô hình ngắt kết nối (Disconnected Model) sử dụng SqlDataAdapter để Fill dữ liệu vào DataTable, sau đó gán dgvData.DataSource = dataTable để nạp dữ liệu hiển thị lên DataGridView.",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    },
    {
        "chapter_id": 4,
        "section_title": "4.4 Chẩn đoán và Xử lý Ngoại lệ SqlException trong ADO.NET",
        "topic_type": "exception",
        "content": "Khi thao tác CSDL SQL Server qua ADO.NET, các lỗi như sai tên Server, sai Database, trùng khóa chính (Error 2627) hoặc vi phạm khóa ngoại (Error 547) sẽ bắn ra ngoại lệ SqlException. Cần bọc khối lệnh CSDL trong try-catch(SqlException ex) để bắt lỗi và hiển thị thông báo sư phạm dễ hiểu cho người dùng.",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    }
]


def insert_csharp_knowledge_chunk(chapter_id: int, section_title: str, topic_type: str, content: str, metadata: dict):
    vector = generate_embedding(content)
    if not vector:
        print(f"[ERROR] Khong sinh duoc vector cho: Chapter {chapter_id} - {section_title}")
        return False
        
    data = {
        "course_code": COURSE_CODE,
        "chapter_id": chapter_id,
        "section_title": section_title,
        "topic_type": topic_type,
        "content": content,
        "embedding": vector,
        "metadata": metadata
    }
    
    try:
        supabase.table("knowledge_vectors").insert(data).execute()
        print(f"[SUCCESS] Chapter {chapter_id} - {section_title} (Dim: {len(vector)})")
        return True
    except Exception as e:
        print(f"[ERROR INSERT SUPABASE] {section_title}: {e}")
        return False


def main():
    print("[INFO] BAT DAU QUY TRINH NAP KHO TRI THUC C# (CSHARP_CD) LÊN SUPABASE...")
    print("")
    
    try:
        supabase.table("courses").upsert({
            "code": COURSE_CODE,
            "name": "Lập trình C# (Trình độ Cao đẳng)",
            "description": "Giáo trình C# cơ bản, OOP C#, Windows Forms Desktop App & Tương tác CSDL ADO.NET SQL Server"
        }).execute()
        print(f"[SUCCESS] Da cap nhat mon hoc '{COURSE_CODE}' vao bang public.courses!")
        print("")
    except Exception as e:
        print(f"[WARN] Luu y bang courses: {e}")
        print("")

    success_count = 0
    for idx, item in enumerate(CSHARP_KNOWLEDGE_CHUNKS, 1):
        ok = insert_csharp_knowledge_chunk(
            chapter_id=item["chapter_id"],
            section_title=item["section_title"],
            topic_type=item["topic_type"],
            content=item["content"],
            metadata=item["metadata"]
        )
        if ok:
            success_count += 1
        time.sleep(0.4)

    print("")
    print("=================================================================")
    print(f"[INFO] HOAN THANH! Da nap thanh cong {success_count}/{len(CSHARP_KNOWLEDGE_CHUNKS)} doan tri thuc C# len CSDL Supabase!")
    print("=================================================================")


if __name__ == "__main__":
    main()
