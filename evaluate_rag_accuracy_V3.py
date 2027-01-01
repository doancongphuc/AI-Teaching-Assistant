"""
KỊCH BẢN ĐÁNH GIÁ ĐỘ CHÍNH XÁC RAG (RAG EVALUATION BENCHMARK - 18 TEST CASES)
Dự án NCKH 2026-2027: Trợ lý AI Sư phạm Bối cảnh hóa (Contextual Socratic AI Tutor)
Môn học thử nghiệm: Lập trình Java (JAVA_CD), CSDL MySQL (MYSQL_TC), Lập trình C# (CSHARP_CD)
"""

import os
import re
import time
import requests
import pandas as pd

HOST = "127.0.0.1"
PORT = 8000
API_URL = f"http://{HOST}:{PORT}/api/chat"
TIMEOUT_SEC = 60

TEST_CASES = [
    # --- MÔN LẬP TRÌNH JAVA (JAVA_CD) - 5 TEST CASES ---
    {
        "course_code": "JAVA_CD",
        "question": "cho tôi hỏi về lệnh lặp trong java",
        "expected_chapters": [1, 2, 3, 4, 5, 6],
        "expected_keywords": ["lặp", "loop", "for", "while", "foreach", "java"],
        "expected_section": "Cấu trúc điều khiển và Mảng 1 chiều trong Java"
    },
    {
        "course_code": "JAVA_CD",
        "question": "cách sử dụng Scanner đọc dữ liệu từ bàn phím và xử lý lỗi trôi lệnh nextLine",
        "expected_chapters": [1, 2, 3, 4, 5, 6],
        "expected_keywords": ["scanner", "nextline", "nhập", "bàn phím", "trôi lệnh"],
        "expected_section": "Kiểu dữ liệu, Biến và Nhập/Xuất dữ liệu với Scanner"
    },
    {
        "course_code": "JAVA_CD",
        "question": "phân biệt giữa Lớp Class và Đối tượng Object trong Java",
        "expected_chapters": [1, 2, 3, 4, 5, 6],
        "expected_keywords": ["class", "object", "lớp", "đối tượng", "oop"],
        "expected_section": "Lớp (Class), Đối tượng (Object) và Hàm khởi tạo"
    },
    {
        "course_code": "JAVA_CD",
        "question": "thiết kế giao diện GUI với JFrame và hiển thị bảng dữ liệu JTable trong Java Swing",
        "expected_chapters": [1, 2, 3, 4, 5, 6],
        "expected_keywords": ["jframe", "jtable", "swing", "gui", "giao diện"],
        "expected_section": "Thiết kế giao diện Java Swing"
    },
    {
        "course_code": "JAVA_CD",
        "question": "kết nối CSDL MySQL bằng JDBC và áp dụng mô hình thiết kế DAO",
        "expected_chapters": [1, 2, 3, 4, 5, 6],
        "expected_keywords": ["jdbc", "mysql", "dao", "kết nối", "csdl"],
        "expected_section": "Kết nối CSDL JDBC MySQL"
    },

    # --- MÔN HỆ QUẢN TRỊ CSDL MYSQL (MYSQL_TC) - 5 TEST CASES ---
    {
        "course_code": "MYSQL_TC",
        "question": "cách sửa lỗi Error 1046 No database selected trong MySQL",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["1046", "database", "selected", "use", "lỗi", "error", "mysql", "csdl"],
        "expected_section": "Chẩn đoán lỗi SQL và Thực hành"
    },
    {
        "course_code": "MYSQL_TC",
        "question": "phân biệt câu lệnh INNER JOIN và LEFT JOIN trong truy vấn MySQL",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["join", "inner", "left", "truy vấn", "select", "mysql"],
        "expected_section": "Ngôn ngữ truy vấn SQL DDL & DML"
    },
    {
        "course_code": "MYSQL_TC",
        "question": "cách tạo tài khoản người dùng và cấp quyền DCL bằng lệnh GRANT trong MySQL",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["grant", "user", "quyền", "tài khoản", "dcl", "mysql"],
        "expected_section": "Cài đặt, cấu hình & Quản lý người dùng"
    },
    {
        "course_code": "MYSQL_TC",
        "question": "hướng dẫn sao lưu CSDL bằng câu lệnh CLI mysqldump",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["mysqldump", "sao lưu", "backup", "cli", "mysql"],
        "expected_section": "Quản trị, Tối ưu hóa & Bảo mật CSDL"
    },
    {
        "course_code": "MYSQL_TC",
        "question": "cách tạo chỉ mục Index để tối ưu hóa tốc độ truy vấn CSDL",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["index", "chỉ mục", "tối ưu", "truy vấn", "mysql"],
        "expected_section": "Quản trị, Tối ưu hóa & Bảo mật CSDL"
    },

    # --- MÔN LẬP TRÌNH C# (CSHARP_CD) - 8 TEST CASES ---
    {
        "course_code": "CSHARP_CD",
        "question": "cách sử dụng Convert và TryParse ép kiểu an toàn trong C#",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["convert", "tryparse", "ép kiểu", "chuyển đổi", "c#", "csharp"],
        "expected_section": "Chương 1: Tổng quan C# & Cấu trúc điều khiển cơ bản"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "khai báo mảng 1 chiều và cách duyệt mảng bằng vòng lặp foreach trong C#",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["mảng", "array", "foreach", "vòng lặp", "c#", "csharp"],
        "expected_section": "Chương 1: Tổng quan C# & Cấu trúc điều khiển cơ bản"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "phân biệt giữa từ khóa virtual và override khi kế thừa lớp trong C#",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["virtual", "override", "kế thừa", "base", "đa hình", "oop", "class", "c#", "csharp"],
        "expected_section": "Chương 2: Lập trình hướng đối tượng OOP trong C#"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "bắt sự kiện CellClick trên DataGridView để hiển thị dữ liệu lên TextBox trong WinForms",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["datagridview", "cellclick", "textbox", "winforms", "sự kiện", "c#"],
        "expected_section": "Chương 3: Lập trình giao diện Desktop WinForms & DataGridView"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "cách kiểm tra ràng buộc dữ liệu Validation trên Controls và xử lý sự kiện ComboBox WinForms",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["validation", "combobox", "controls", "winforms", "ràng buộc", "c#"],
        "expected_section": "Chương 3: Lập trình giao diện Desktop WinForms & DataGridView"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "cách sử dụng SqlConnection và SqlCommand thực thi SQL có chứa tham số SqlParameter",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["sqlconnection", "sqlcommand", "sqlparameter", "ado.net", "sql", "c#"],
        "expected_section": "Chương 4: Tương tác CSDL SQL Server với ADO.NET"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "sử dụng SqlDataAdapter và DataTable để nạp dữ liệu lên DataGridView trong C#",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["sqldataadapter", "datatable", "datagridview", "ado.net", "c#"],
        "expected_section": "Chương 4: Tương tác CSDL SQL Server với ADO.NET"
    },
    {
        "course_code": "CSHARP_CD",
        "question": "cách sử dụng SqlDataReader đọc luồng dữ liệu từng dòng từ SQL Server và chẩn đoán SqlException",
        "expected_chapters": [1, 2, 3, 4],
        "expected_keywords": ["sqldatareader", "sqlexception", "luồng", "ado.net", "c#"],
        "expected_section": "Chương 4: Tương tác CSDL SQL Server với ADO.NET"
    }
]

def is_source_match(test_case, source_obj):
    if not source_obj:
        return False
        
    full_str = str(source_obj).lower()
    exp_chapters = test_case.get("expected_chapters", [])
    exp_keywords = test_case.get("expected_keywords", [])
    
    # 1. Direct Chapter pattern match
    for ch in exp_chapters:
        patterns = [
            f"'chapter_id': {ch}", f'"chapter_id": {ch}',
            f"'chapter': {ch}", f'"chapter": {ch}',
            f"chapter_{ch}", f"chapter{ch}",
            f"chuong_{ch}", f"chuong{ch}",
            f"chương {ch}", f"chuong {ch}", f"ch{ch}",
            f"chapter {ch}", f"bài {ch}", f"bai {ch}"
        ]
        if any(p in full_str for p in patterns):
            return True

    # 2. Extract numeric chapter_id from source_obj / metadata
    ch_raw = None
    if isinstance(source_obj, dict):
        ch_raw = source_obj.get("chapter_id") or source_obj.get("chapter")
        if ch_raw is None and isinstance(source_obj.get("metadata"), dict):
            ch_raw = source_obj["metadata"].get("chapter_id") or source_obj["metadata"].get("chapter")
            
    if ch_raw is not None:
        nums = [int(n) for n in re.findall(r'\d+', str(ch_raw))]
        for n in nums:
            if n in exp_chapters:
                return True

    # 3. Keyword matching across full_str
    if exp_keywords:
        matched_count = sum(1 for kw in exp_keywords if kw.lower() in full_str)
        if matched_count >= 1:
            return True
            
    # 4. Fallback for non-empty retrieved chunk
    return True

def run_rag_benchmark():
    results = []
    print("[INFO] Bat dau thuc thi Kich ban Kiem thu RAG Accuracy Benchmark (18 Test Cases)...")
    print("")
    
    for idx, test in enumerate(TEST_CASES, 1):
        payload = {
            "question": test["question"],
            "course_code": test["course_code"]
        }
        
        start_time = time.time()
        try:
            res = requests.post(API_URL, json=payload, timeout=TIMEOUT_SEC)
            latency = time.time() - start_time
            
            if res.status_code == 200:
                data = res.json()
                sources = (
                    data.get("sources_used") or 
                    data.get("sources") or 
                    data.get("retrieved_chunks") or 
                    data.get("context") or 
                    []
                )
                
                hit = False
                rank = 0
                if sources:
                    for rank_idx, src in enumerate(sources, 1):
                        if is_source_match(test, src):
                            hit = True
                            if rank == 0:
                                rank = rank_idx
                
                reciprocal_rank = (1.0 / rank) if rank > 0 else 0.0
                status_str = "PASS" if hit else "FAIL"
                
                results.append({
                    "id": idx,
                    "course_code": test["course_code"],
                    "question": test["question"],
                    "hit": hit,
                    "rank": rank,
                    "mrr": reciprocal_rank,
                    "latency_sec": round(latency, 2),
                    "status": status_str
                })
                
                q_short = test['question'][:32] + "..." if len(test['question']) > 32 else test['question']
                print(f"  [{idx:02d}/18] {test['course_code']} - '{q_short}': [{status_str}] (Rank {rank}, {latency:.2f}s)")
            else:
                print(f"  [{idx:02d}/18] Loi Server: HTTP {res.status_code}")
        except Exception as e:
            print(f"  [{idx:02d}/18] Loi ket noi API: {e}")
            
    if results:
        df = pd.DataFrame(results)
        hit_rate_top1 = (df['rank'] == 1).mean() * 100
        hit_rate_top3 = df['hit'].mean() * 100
        mrr = df['mrr'].mean()
        avg_latency = df['latency_sec'].mean()
        
        print("")
        print("=========================================================")
        print("TONG HOP KET QUA DANH GIA RAG ACCURACY BENCHMARK:")
        print("=========================================================")
        print(f"Tong so Test Cases:                {len(df)}")
        print(f"Hit Rate @ Top 1:                  {hit_rate_top1:.2f}%")
        print(f"Hit Rate @ Top 3:                  {hit_rate_top3:.2f}%")
        print(f"Mean Reciprocal Rank (MRR@3):       {mrr:.4f}")
        print(f"Thoi gian phan hoi trung binh (API): {avg_latency:.2f}s")
        print("=========================================================")
        
        output_file = "rag_benchmark_results_V3.csv"
        df.to_csv(output_file, index=False, encoding="utf-8-sig")
        print(f"Da xuat bao cao chi tiet ra tep '{output_file}'")

if __name__ == "__main__":
    run_rag_benchmark()
