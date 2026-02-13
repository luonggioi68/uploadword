from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import pypandoc
import cloudinary
import cloudinary.uploader
import shutil
import os
from bs4 import BeautifulSoup
import re

app = FastAPI()

# Cho phép Vercel gọi sang
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cấu hình Cloudinary (Điền thông tin thật của bạn vào đây)
cloudinary.config( 
  cloud_name = "dcnsjzq0i", 
  api_key = "YOUR_API_KEY", 
  api_secret = "YOUR_API_SECRET",
  secure = True
)

# Cài đặt Pandoc tự động khi server khởi động
# (Mẹo quan trọng để chạy được trên Render)
try:
    pypandoc.ensure_pandoc_installed()
except:
    pass

@app.post("/convert")
async def convert_word(file: UploadFile = File(...)):
    # 1. Lưu file tạm
    temp_filename = f"temp_{file.filename}"
    with open(temp_filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # 2. Convert Word -> HTML
        output = pypandoc.convert_file(temp_filename, 'html', extra_args=['--mathjax'])
        
        # 3. Xử lý ảnh & Phân tích cấu trúc (Logic cũ của chúng ta)
        soup = BeautifulSoup(output, 'lxml')
        images = soup.find_all('img')
        for img in images:
            if img.get('src') and os.path.exists(img['src']):
                try:
                    res = cloudinary.uploader.upload(img['src'], folder="gameedu")
                    img['src'] = res['secure_url']
                    if img.get('style'): del img['style']
                except: pass
        
        # Gọi hàm parse logic (Bạn copy hàm parse_structure_logic vào đây nhé)
        questions = parse_structure_logic(str(soup))
        
        return {"questions": questions}

    except Exception as e:
        return {"error": str(e)}
    finally:
        # Dọn dẹp file tạm
        if os.path.exists(temp_filename): os.remove(temp_filename)

# --- COPY HÀM parse_structure_logic VÀO DƯỚI ĐÂY ---
def parse_structure_logic(html_text):
    # (Dán lại logic parse từ bài trước vào đây)
    # ... code parse ...
    return [] # Placeholder