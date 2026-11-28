from __future__ import annotations

import os
import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from chatbot import (
    answer_question, 
    build_system_prompt,
    project_names,
    ChatResponse,
    ChatRequest,
    DATA_DIR
)

from config import get_config


logger = logging.getLogger("portfolio-chatbot")
logging.basicConfig(level=logging.INFO)

cfg = get_config()
limiter = Limiter(key_func=get_remote_address)

@asynccontextmanager
async def lifespan(app: FastAPI):
    build_system_prompt()
    logger.info("Loaded projects: %s", ", ".join(project_names()))
    yield


app = FastAPI(title="My Portfolio Chatbot", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cfg.CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/health")
async def health(): 
    return {"status": "ok"}


@app.post("/chat", response_class=ChatResponse)
@limiter.limit(cfg.RATE_LIMIT)
async def chat(
    request: Request,
    req: ChatRequest
) -> ChatResponse:
    try:
        return await asyncio.wait_for(
            answer_question(req=req),
            timeout=cfg.REQUEST_TIMEOUT_SEC
        )
    except asyncio.TimeoutError:
        logger.warning("Timeout for session=%s", req.session_id)
        raise HTTPException(
            status_code=504,
            detail="The assistant took too long. Please try again."
        )
    except Exception:
        logger.exception("Chat failed for session=%s", req.session_id)
        raise HTTPException(
            status_code=502, 
            detail="The assistant is unavailable right now."
        )
        

@app.get("/get-resume")
@limiter.limit(cfg.RATE_LIMIT)
async def get_resume(request: Request) -> FileResponse:
    RESUME_PATH = DATA_DIR / "Resume.pdf"
    if not RESUME_PATH.is_file():
        logger.error("Resume file missing at %s", RESUME_PATH)
        raise HTTPException(
            status_code=404, 
            detail="Resume not found."
        )

    return FileResponse(
        path=RESUME_PATH,
        media_type="application/pdf",
        filename="Vishal_Ladoiya_Resume.pdf",
    )
    
    
@app.get("/project-report")
@limiter.limit(cfg.RATE_LIMIT)
async def get_project_report(request: Request) -> FileResponse:
    PATH = DATA_DIR / "project-report.pdf"
    if not PATH.is_file():
        logger.error("Project file missing at %s", PATH)
        raise HTTPException(
            status_code=404, 
            detail="Resume not found."
        )

    return FileResponse(
        path=PATH,
        media_type="application/pdf",
        filename="dlgenAI-project-report.pdf",
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
