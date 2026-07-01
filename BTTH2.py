from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional

# ==========================================
# 1. Định nghĩa Schemas (Pydantic Models)
# ==========================================

class StudentCreate(BaseModel):
    id: int
    code: str = Field(..., min_length=1)  # Khóa chính, không được rỗng
    name: str = Field(..., min_length=1)  # Không được rỗng
    email: str = Field(..., min_length=1) # Không được rỗng
    age: int = Field(..., gt=0)           # Tuổi phải lớn hơn 0

class StudentUpdate(BaseModel):
    code: Optional[str] = Field(None, min_length=1)
    name: Optional[str] = Field(None, min_length=1)
    email: Optional[str] = Field(None, min_length=1)
    age: Optional[int] = Field(None, gt=0)

# ==========================================
# 2. Khởi tạo Ứng dụng & Dữ liệu mẫu
# ==========================================

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

# ==========================================
# 3. Định nghĩa các Endpoints (API Routes)
# ==========================================

# [POST] Thêm học viên mới
@app.post("/students")
def create_student(new_student: StudentCreate):
    # Kiểm tra trùng id hoặc trùng code
    for student in students:
        if student["id"] == new_student.id:
            return {
                "message": "Học viên với ID này đã tồn tại",
                "data": student
            }
        if student["code"] == new_student.code:
            return {
                "message": "Mã học viên (code) không được trùng",
                "data": student
            }
            
    # Thêm học viên mới vào danh sách
    students.append({
        "id": new_student.id,
        "code": new_student.code,
        "name": new_student.name,
        "email": new_student.email,
        "age": new_student.age
    })
    return {
        "message": "Đã thêm học viên thành công",
        "data": new_student
    }

# [GET] Lấy danh sách học viên kết hợp tìm kiếm và lọc
@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = Query(None, gt=0),
    max_age: Optional[int] = Query(None, gt=0)
):
    results = students
    
    # 1. Tìm kiếm theo keyword (name, code, hoặc email - không phân biệt hoa thường)
    if keyword:
        kw = keyword.lower()
        results = [
            s for s in results 
            if kw in s["name"].lower() or kw in s["code"].lower() or kw in s["email"].lower()
        ]
        
    # 2. Lọc theo độ tuổi nhỏ nhất (min_age)
    if min_age is not None:
        results = [s for s in results if s["age"] >= min_age]
        
    # 3. Lọc theo độ tuổi lớn nhất (max_age)
    if max_age is not None:
        results = [s for s in results if s["age"] <= max_age]
        
    return {
        "message": "Danh sách học viên kết hợp bộ lọc",
        "count": len(results),
        "data": results
    }

# [GET] Lấy chi tiết học viên theo ID
@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return {
                "message": "Chi tiết học viên cần tìm",
                "data": student
            }
            
    # Trả lỗi nếu không tìm thấy theo đúng yêu cầu bài toán
    raise HTTPException(status_code=404, detail="Student not found")

# [PUT] Cập nhật thông tin học viên
@app.put("/students/{student_id}")
def update_student(student_id: int, update_data: StudentUpdate):
    for student in students:
        if student["id"] == student_id:
            # Kiểm tra nếu update_data có truyền code mới thì mới check trùng code
            if update_data.code and update_data.code != student["code"]:
                for s in students:
                    if s["code"] == update_data.code:
                        return {"message": "Mã học viên (code) đã tồn tại trên hệ thống"}

            # Cập nhật các trường dữ liệu nếu chúng được truyền lên (không phải None)
            if update_data.code is not None: student["code"] = update_data.code
            if update_data.name is not None: student["name"] = update_data.name
            if update_data.email is not None: student["email"] = update_data.email
            if update_data.age is not None: student["age"] = update_data.age
            
            return {
                "message": "Đã cập nhật thành công thông tin học viên",
                "data": student
            }
            
    raise HTTPException(status_code=404, detail="Student not found")

# [DELETE] Xóa học viên theo ID
@app.delete("/students/{student_id}")
def delete_student_by_id(student_id: int):
    for student in students:
        if student["id"] == student_id:
            students.remove(student)
            return {
                "message": "Đã xóa học viên thành công",
                "data": students
            }
            
    raise HTTPException(status_code=404, detail="Student not found")