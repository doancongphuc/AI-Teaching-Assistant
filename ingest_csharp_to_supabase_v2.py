"""
SCRIPT NAP TRI THUC VA EMBEDDING VAN HANH RAG CHO MON LAP TRINH C# (CSHARP_CD)
Du an NCKH 2026-2027: Tro ly AI Su pham Boi canh hoa (Contextual Socratic AI Tutor)
"""

import os
import sys
import time
from typing import List, Dict, Any

# 1. Thiet lap thu vien Supabase
try:
    from supabase import create_client, Client
except ImportError:
    print("[ERROR] Chua cai dat supabase-py. Vui long chay: pip install supabase")
    sys.exit(1)

# 2. Thiet lap thu vien Google GenAI
try:
    from google import genai
except ImportError:
    try:
        import google.generativeai as genai_legacy
        genai = None
    except ImportError:
        print("[ERROR] Chua cai dat google-genai. Vui long chay: pip install google-genai")
        sys.exit(1)

# ===================================================================
# CAU HINH THONG SO KET NOI (DIEN THONG TIN CUA BAN VAO DAY)
# ===================================================================
SUPABASE_URL = "https://ishfzasiohzzgaaqeowf.supabase.co"  # Project URL 
SUPABASE_KEY = "sb_secret_49a8F_cUjBWx7WWKRlr4RA_CSgZKch9" # service_role key 

GEMINI_API_KEY = "AQ.Ab8RN6K-ui2VOw10yosWWLk0RmnHZVfyD3zpCxaxFvfqkL6leQ"

#GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "your-gemini-api-key")

COURSE_CODE = "CSHARP_CD"
EMBEDDING_MODELS = ["gemini-embedding-2", "text-embedding-004", "embedding-001"]

# Khoi tao Supabase Client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Khoi tao Gemini Client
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
    """Tao Vector Embedding tu text va ep chieu 1536 cho Supabase"""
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
        except Exception:
            continue
            
    print("[ERROR] Khong sinh duoc Vector Embedding voi cac mo hinh Gemini.")
    return []


# DANH SACH 13 CHUNKS TRI THUC CHUAN HOA MON C# (CSHARP_CD)
CSHARP_KNOWLEDGE_CHUNKS = [
    # CHUONG 1
    {
        "chapter_id": 1,
        "section_title": "1.1 Tong quan ngon ngu C# va Nen tang .NET Framework",
        "topic_type": "concept",
        "content": "Ngon ngu C# la ngon ngu lap trinh huong doi tuong hien dai do Microsoft phat trien, chay tren nen tang .NET Framework / .NET Core. Ma nguon C# sau khi bien dich bang csc se tao ra tep trung gian CIL (Common Intermediate Language) / MSIL va duoc quan ly bai CLR (Common Language Runtime). C# co cu phap chat che, ho tro quan ly bo nho tu dong thong qua co che gom rac Garbage Collection (GC).",
        "metadata": {"source": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter": 1}
    },
    {
        "chapter_id": 1,
        "section_title": "1.2 Nhap xuat du lieu va Ep kieu an toan voi TryParse",
        "topic_type": "syntax",
        "content": "Trong C# Console, nhap xuat du lieu su dung Console.ReadLine() va Console.WriteLine(). De chuyen doi kieu du lieu tu chuoi van ban sang so nguyen hoac so thuc mot cach an toan, tranh ngoai le FormatException, C# cung cap phuong thuc int.TryParse(str, out result) hoac double.TryParse(str, out result). Phuong thuc tra ve gia tri boolean (true/false) cho biet chuyen doi thanh cong hay that bai.",
        "metadata": {"source": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter": 1}
    },
    {
        "chapter_id": 1,
        "section_title": "1.3 Vong lap foreach va Thao tac tren Mang 1 chieu",
        "topic_type": "syntax",
        "content": "C# ho tro cau truc vong lap foreach (var item in collection) giup duyet qua tung phan tu cua mang hoac tap hop mot cach ngan gon va an toan ma khong can quan ly chi so mang. Khi lam viec voi mang 1 chieu T[], chi so mang bat dau tu 0 den array.Length - 1. Neu truy cap ngoai pham vi nay, he thong se nem ra ngoai le IndexOutOfRangeException.",
        "metadata": {"source": "1.Chuong1 Tong quan lap trinh CSharp.pdf", "chapter": 1}
    },

    # CHUONG 2
    {
        "chapter_id": 2,
        "section_title": "2.1 Lop Class, Doi tuong Object va Thuoc tinh Property",
        "topic_type": "oop",
        "content": "Trong C#, Lop (Class) la khuan mau dong goi du lieu (fields) va hanh vi (methods). Thuoc tinh (Property) su dung cu phap Auto-implemented Properties { get; set; } de dong goi thong tin an toan. Khoi tao doi tuong su dung tu khoa new ket hop voi Constructor. Tu khoa this dai dien cho the hien hien tai cua doi tuong trong lop.",
        "metadata": {"source": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter": 2}
    },
    {
        "chapter_id": 2,
        "section_title": "2.2 Ke thua, Tu khoa base va Da hinh virtual / override",
        "topic_type": "oop",
        "content": "C# ho tro don ke thua lop bang dau hai cham (:). Lop con goi Constructor hoac phuong thuc cua lop cha thong qua tu khoa base. De thuc hien da hinh (Polymorphism), phuong thuc o lop cha phai khai bao tu khoa virtual, va phuong thuc o lop con muon ghi de phai su dung tu khoa override voi dung chu ky ham.",
        "metadata": {"source": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter": 2}
    },
    {
        "chapter_id": 2,
        "section_title": "2.3 Giao dien Interface va Lop truu tuong Abstract Class",
        "topic_type": "oop",
        "content": "Lop truu tuong (abstract class) chua phuong thuc abstract khong co than ham va khong the khoi tao truc tiep. Interface trong C# chi chua chu ky phuong thuc/thuoc tinh ma khong chua phan trien khai (mac dinh), cho phap mot lop thuc thi (implement) nhieu Interface de mo phong da ke thua.",
        "metadata": {"source": "2.Chuong 2 - Lap trinh  OOP trong CSharp.pdf", "chapter": 2}
    },

    # CHUONG 3
    {
        "chapter_id": 3,
        "section_title": "3.1 Lap trinh Giao dien Windows Forms co ban",
        "topic_type": "gui",
        "content": "Windows Forms (WinForms) la cong cu thiet ke giao dien Desktop tren C#. Cac Controls co ban gom Form, Label, TextBox, Button, ComboBox, RadioButton. Su kien Click cua Button duoc xu ly thong qua Event Handler. Du lieu tu TextBox duoc lay qua thuoc tinh txtInput.Text.",
        "metadata": {"source": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter": 3}
    },
    {
        "chapter_id": 3,
        "section_title": "3.2 Hien thi du lieu va Xu ly su kien CellClick DataGridView",
        "topic_type": "gui",
        "content": "Control DataGridView dung de hien thi du lieu dang bang. Khi nguoi dung nhap vao mot dong tren DataGridView, su kien CellClick duoc kich hoat. Nguoi dung co the lay du lieu dong hien tai qua dgvData.Rows[e.RowIndex].Cells['ColName'].Value.ToString() de hien thi nguoc len cac TextBox chinh sua.",
        "metadata": {"source": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter": 3}
    },
    {
        "chapter_id": 3,
        "section_title": "3.3 Kiem tra Rang buoc Du lieu Validation tren WinForms",
        "topic_type": "validation",
        "content": "Validation giup dam bao du lieu nhap vao dung quy dinh truoic khi xu ly. Can kiem tra rong string.IsNullOrWhiteSpace(txt.Text), dung int.TryParse() kiem tra so hop le, va hien thi thong bao loi bang MessageBox.Show('Thong bao', 'Tieu de', MessageBoxButtons.OK, MessageBoxIcon.Warning).",
        "metadata": {"source": "3. Chuong 3 - Lap trinh ung dung WinForms.pdf", "chapter": 3}
    },

    # CHUONG 4
    {
        "chapter_id": 4,
        "section_title": "4.1 Ket noi CSDL SQL Server voi ADO.NET qua SqlConnection va SqlCommand",
        "topic_type": "ado_net",
        "content": "ADO.NET ket noi SQL Server thong qua Microsoft.Data.SqlClient. Doi tuong SqlConnection quan ly chuoi ket noi ConnectionString. Doi tuong SqlCommand thuc thi cau lenh SQL (ExecuteNonQuery cho INSERT/UPDATE/DELETE, ExecuteScalar cho gia tri don, ExecuteReader cho doc du lieu).",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    },
    {
        "chapter_id": 4,
        "section_title": "4.2 Phong meo SQL Injection voi Tham so SqlParameter",
        "topic_type": "ado_net",
        "content": "De bao mat ung dung va meo SQL Injection, tuyet doi khong noi chuoi truc tiep cau lenh SQL tu TextBox. ADO.NET bat buoc su dung tham so SqlParameter bang cu phap cmd.Parameters.AddWithValue('@MaSV', txtMaSV.Text). Ky thuat nay giup SQL Server xu ly tham so dung kieu du lieu va vo hieu hoa cac chuoi doc hai.",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    },
    {
        "chapter_id": 4,
        "section_title": "4.3 Doc du lieu luong SqlDataReader va Mo hinh Ngat ket noi SqlDataAdapter / DataTable",
        "topic_type": "ado_net",
        "content": "SqlDataReader cung cap co che doc du lieu mot chieu, chi tien (read-only, forward-only) voi toc do cao. Mo hinh ngat ket noi (Disconnected Model) su dung SqlDataAdapter de Fill du lieu vao DataTable, sau do gan dgvData.DataSource = dataTable de hien thi len DataGridView.",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    },
    {
        "chapter_id": 4,
        "section_title": "4.4 Chan doan va Xu ly Ngoai le SqlException",
        "topic_type": "exception",
        "content": "Khi thao tac CSDL, cac loi nhu sai ten Server, sai Database, trung khoa chinh (Error 2627) hoac vi pham khoa ngoai (Error 547) se ban ra ngoai le SqlException. Can boc khoi lenh CSDL trong try-catch(SqlException ex) de bat loi va hien thi thong bao su pham de hieu cho nguoi dung.",
        "metadata": {"source": "4.Chuong 4 - Tuong tac CSDL ADONET.pdf", "chapter": 4}
    }
]


def insert_csharp_knowledge_chunk(chapter_id: int, section_title: str, topic_type: str, content: str, metadata: dict):
    """Ham tao Vector va nap 1 doan tri thuc C# len Supabase"""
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
        print(f"[SUCCESS] Chapter {chapter_id} - {section_title} (Vector dim: {len(vector)})")
        return True
    except Exception as e:
        print(f"[ERROR INSERT SUPABASE] {section_title}: {e}")
        return False


def main():
    print("[INFO] BAT DAU QUY TRINH NAP KHO TRI THUC C# (CSHARP_CD) LEN SUPABASE...")
    print("")
    
    # Cap nhat thong tin mon hoc
    try:
        supabase.table("courses").upsert({
            "code": COURSE_CODE,
            "name": "Lap trinh C# (Trinh do Cao dang)",
            "description": "Giao trinh C# co ban, OOP C#, Windows Forms Desktop App & Tuong tac CSDL ADO.NET SQL Server"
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
        time.sleep(0.3)

    print("")
    print("=================================================================")
    print(f"[INFO] HOAN THANH! Da nap thanh cong {success_count}/{len(CSHARP_KNOWLEDGE_CHUNKS)} doan tri thuc C# len CSDL Supabase!")
    print("=================================================================")


if __name__ == "__main__":
    main()
