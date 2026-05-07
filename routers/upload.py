from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import uuid
import shutil
from fastapi import APIRouter

router = APIRouter(prefix="/api/handle",tags=["file"])


BASE_DIR = Path(__file__).parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
	if not file.filename.lower().endswith(".pdf"):
		raise HTTPException(status_code=400, detail="Only PDF files are allowed")
	file_id = uuid.uuid4().hex
	dest_dir = UPLOAD_DIR / file_id
	dest_dir.mkdir()
	dest_path = dest_dir / file.filename
	with dest_path.open("wb") as f:
		shutil.copyfileobj(file.file, f)
	return {"file_id": file_id, "filename": file.filename}


@router.get("/download/{file_id}")
def download_file(file_id: str):
	dir_path = UPLOAD_DIR / file_id
	if not dir_path.exists() or not dir_path.is_dir():
		raise HTTPException(status_code=404, detail="File not found")
	files = [p for p in dir_path.iterdir() if p.is_file()]
	if not files:
		raise HTTPException(status_code=404, detail="File not found")
	# 使用第一个文件（通常是上传时的原始文件）
	file_path = sorted(files)[0]
	return FileResponse(file_path, media_type="application/pdf", filename=file_path.name)


router.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")



