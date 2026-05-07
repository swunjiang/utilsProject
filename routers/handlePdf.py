from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid
import shutil
from fastapi import APIRouter

router = APIRouter(prefix="/api/file",tags=["file"])
BASE_DIR = Path(__file__).parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
RES_DIR = BASE_DIR / "results"
if not Path.exists(RES_DIR):
    Path.mkdir(RES_DIR)

@router.get("/pdf_img/{file_id}")
def pdf_img(target_id: str):
	dir_path = UPLOAD_DIR / target_id
	if not dir_path.exists() or not dir_path.is_dir():
		raise HTTPException(status_code=404, detail="File not found")
	files = [p for p in dir_path.iterdir() if p.is_file()]
	print(files)
	if not files:
		raise HTTPException(status_code=404, detail="File not found")
	# 使用第一个文件（通常是上传时的原始文件）
	file_path = sorted(files)[0]
	return FileResponse(file_path, media_type="application/pdf", filename=file_path.name)
