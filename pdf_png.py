import fitz
import os
#处理文件并保存在result中
def pdfTopng(filename:str,file_id):
    doc = fitz.open(filename)
    res = []
    
    # 创建保存目录
    save_dir = f"results/{file_id}"
    os.makedirs(save_dir, exist_ok=True)
    
    for count, page in enumerate(doc):
        pixmap = page.get_pixmap()
        pixmap.save(f"{save_dir}/{count}.png")
        res.append(f"{count}.png 已完成")
    return res
