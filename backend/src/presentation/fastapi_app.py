from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.presentation.routers import admin, analytics, auth, catalog, estimate
from src.presentation.routers import master_hub, pdf_export, public

app = FastAPI(title="InkScale NK", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(public.router)
app.include_router(estimate.router)
app.include_router(master_hub.router)
app.include_router(catalog.router)
app.include_router(analytics.router)
app.include_router(admin.router)
app.include_router(pdf_export.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
