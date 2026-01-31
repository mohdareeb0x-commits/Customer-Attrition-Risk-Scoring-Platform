from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates


router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(
        "index.html", {
            "request": request
        }
    )


@router.get("/form", response_class=HTMLResponse)
async def render_form(request: Request):
    return templates.TemplateResponse(
        "form.html", {
            "request": request
        }
    )


@router.get("/batch", response_class=HTMLResponse)
async def render_batch(request: Request):
    return templates.TemplateResponse(
        "batch.html", {
            "request": request
        }
    )


@router.get("/documentation", response_class=HTMLResponse)
async def render_docs(request: Request):
    return templates.TemplateResponse(
        "docs.html", {
            "request": request
        }
    )
