
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routes.query import router as query_router
from api.routes.system import router as system_router
from api.routes.upload import router as upload_router
from core.config import settings

app = FastAPI(
    title="AI Knowledge Assistant",
    description="Internal Knowledge Assistant API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(system_router)
app.include_router(query_router)
app.include_router(upload_router)
