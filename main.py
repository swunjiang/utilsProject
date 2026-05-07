from fastapi import FastAPI
from routers import upload, handlePdf

app = FastAPI()
app.include_router(upload.router)
app.include_router(handlePdf.router)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
