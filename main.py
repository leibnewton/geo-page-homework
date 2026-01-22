from fastapi import FastAPI
from router import router
import uvicorn

app = FastAPI()

# 包含路由
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)