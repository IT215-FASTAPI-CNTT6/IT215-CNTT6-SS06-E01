from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional

app = FastAPI()

# Pydantic models để kiểm tra dữ liệu đầu vào
class StudentSchema(BaseModel):
    code: str = Field(..., min_length=1, description="Mã học viên không được rỗng")
    name: str = Field(..., min_length=1, description="Tên không được rỗng")
    email: str = Field(..., min_length=1, description="Email không được rỗng")
    age: int = Field(..., gt=0, description="Tuổi phải lớn hơn 0")

class UpdateStudentSchema(BaseModel):
    code: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = Field(None, gt=0)

# Dữ liệu giả lập
students  = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

# 1. Lấy danh sách (có hỗ trợ tìm kiếm & lọc)
@app.get("/students")
def get_all_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
):
    filtered_list = students 
    
    if keyword:
        query = keyword.lower()
        filtered_list = [
            student for student in filtered_list 
            if query in student["name"].lower() or query in student["code"].lower() or query in student["email"].lower()
        ]
    
    if min_age is not None:
        filtered_list = [student for student in filtered_list if student["age"] >= min_age]
        
    if max_age is not None:
        filtered_list = [student for student in filtered_list if student["age"] <= max_age]
        
    return filtered_list

# 2. Lấy chi tiết
@app.get("/students/{student_id}")
def get_student_by_id(student_id: int):
    for student in students :
        if student["id"] == student_id:
            return student
    raise HTTPException(status_code=404, detail="Student not found")

# 3. Thêm học viên
@app.post("/students")
def add_new_student(student: StudentSchema):
    # Kiểm tra trùng code
    if any(s["code"].lower() == student.code.lower() for s in students ):
        raise HTTPException(status_code=422, detail="Student code already exists")
    
    new_id = max([s["id"] for s in students ], default=0) + 1
    new_student = {
        "id": new_id,
        "code": student.code,
        "name": student.name,
        "email": student.email,
        "age": student.age
    }
    students .append(new_student)
    return new_student

# 4. Cập nhật học viên
@app.put("/students/{student_id}")
def update_student_info(student_id: int, update: UpdateStudentSchema):
    for student in students :
        if student["id"] == student_id:
            if update.code: student["code"] = update.code
            if update.name: student["name"] = update.name
            if update.email: student["email"] = update.email
            if update.age: student["age"] = update.age
            return {"message": "Cập nhật thành công", "data": student}
            
    raise HTTPException(status_code=404, detail="Student not found")

# 5. Xóa học viên
@app.delete("/students/{student_id}")
def remove_student(student_id: int):
    for index, student in enumerate(students ):
        if student["id"] == student_id:
            return students .pop(index)
            
    raise HTTPException(status_code=404, detail="Student not found")