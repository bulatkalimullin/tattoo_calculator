import uvicorn

if __name__ == "__main__":
    uvicorn.run("src.presentation.fastapi_app:app", host="0.0.0.0", port=8000, reload=True)
