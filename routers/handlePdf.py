from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid
import shutil
import zipfile
import io
from fastapi import APIRouter
from pdf_png import pdfTopng

router = APIRouter(prefix="/api/file",tags=["handle"])
BASE_DIR = Path(__file__).parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
RES_DIR = BASE_DIR / "results"
if not Path.exists(RES_DIR):
    Path.mkdir(RES_DIR)

@router.get("/pdf_img/{file_id}")
def pdf_img(file_id: str):
	"""获取转换后的PNG图片列表"""
	upload_dir = UPLOAD_DIR / file_id
	if not upload_dir.exists() or not upload_dir.is_dir():
		raise HTTPException(status_code=404, detail="File not found")
	
	# 获取上传的PDF文件
	pdf_files = [p for p in upload_dir.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
	if not pdf_files:
		raise HTTPException(status_code=404, detail="No PDF file found")
	
	# 获取或转换PNG文件
	pdf_path = sorted(pdf_files)[0]
	
	# 检查是否已转换，否则进行转换
	results_dir = RES_DIR / file_id
	if not results_dir.exists():
		pdfTopng(str(pdf_path), file_id)
	
	# 获取转换后的PNG文件
	png_files = sorted([p for p in results_dir.iterdir() if p.suffix.lower() == ".png"]) if results_dir.exists() else []
	if not png_files:
		raise HTTPException(status_code=404, detail="No PNG images found")
	
	# 返回PNG文件列表信息
	return JSONResponse({
		"file_id": file_id,
		"total_pages": len(png_files),
		"images": [{"page": i, "filename": p.name} for i, p in enumerate(png_files)]
	})

@router.get("/download_image/{file_id}/{page}")
def download_image(file_id: str, page: int):
	"""下载指定页面的PNG图片"""
	image_path = RES_DIR / file_id / f"{page}.png"
	if not image_path.exists():
		raise HTTPException(status_code=404, detail="Image not found")
	return FileResponse(image_path, media_type="image/png", filename=f"page_{page}.png")

@router.get("/download_zip/{file_id}")
def download_zip(file_id: str):
	"""下载所有PNG图片的压缩包"""
	results_dir = RES_DIR / file_id
	if not results_dir.exists() or not results_dir.is_dir():
		raise HTTPException(status_code=404, detail="File not found")
	
	# 获取所有PNG文件
	png_files = sorted([p for p in results_dir.iterdir() if p.suffix.lower() == ".png"])
	if not png_files:
		raise HTTPException(status_code=404, detail="No images found")
	
	# 创建ZIP文件
	zip_buffer = io.BytesIO()
	with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
		for png_file in png_files:
			zip_file.write(png_file, arcname=png_file.name)
	
	zip_buffer.seek(0)
	return StreamingResponse(
		iter([zip_buffer.getvalue()]),
		media_type="application/zip",
		headers={"Content-Disposition": f"attachment; filename={file_id}_images.zip"}
	)
