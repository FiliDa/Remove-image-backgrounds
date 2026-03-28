from fastapi import APIRouter, Request, UploadFile, File, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from pathlib import Path
from tempfile import NamedTemporaryFile
from .config import settings
from .services.coreapi import call_core_photo2photo
from .routers.photo import remove_background_pipeline

templates = Jinja2Templates(directory=str(Path(__file__).resolve().parent.parent / "templates"))

router = APIRouter(prefix="/admin", tags=["admin-ui"]) 

@router.get("/")
def admin_root():
    return RedirectResponse(url="/admin/tester")

@router.get("/tester", response_class=HTMLResponse)
def tester(request: Request):
    return templates.TemplateResponse("tester.html", {"request": request, "result": None, "example": None, "default_prompt": settings.prompt_default})

@router.post("/tester", response_class=HTMLResponse)
def tester_submit(
    request: Request,
    image: UploadFile = File(...),
    prompt: str = Form(default=settings.prompt_default),
):
    example_text = None
    try:
        api_result = remove_background_pipeline(image=image, prompt=prompt)
        url = api_result.get("url")
        example_text = _format_example(prompt, image.filename, settings.default_user_id, settings.default_app_id, 200, api_result)
        return templates.TemplateResponse("tester.html", {"request": request, "result": url, "example": example_text})
    except Exception as e:
        example_text = _format_example(prompt, image.filename, settings.default_user_id, settings.default_app_id, 400, {"error": str(e)})
        return templates.TemplateResponse("tester.html", {"request": request, "result": None, "error": str(e), "example": example_text})

@router.get("/example", response_class=HTMLResponse)
def example_page(request: Request):
    sample = _format_example(settings.prompt_default, "sample.jpg", settings.default_user_id, settings.default_app_id, 200, {"detail": "success", "status": 200, "url": "https://example.com/result.png"})
    return templates.TemplateResponse("example.html", {"request": request, "example": sample})

def _format_example(prompt: str, filename: str, user_id: str, app_id: str, status_code: int, body: dict):
    return "\n".join([
        f"[Request]: POST /api/v1/remove-background-pipeline",
        "[Headers]:",
        "Accept: application/json",
        "Content-Type: multipart/form-data",
        "[Body]:",
        "image: <binary> (" + filename + ")",
        "prompt: \"" + prompt + "\"",
        "",
        "[External call]: POST https://trust.coreapis.space/qwen/api/v1/photo2photo?user_id=" + user_id + "&app_id=" + app_id,
        "Form: image=<binary>, body={\"promptText\": \"" + prompt + "\"}",
        "",
        "[Response]:",
        f"[Status Code]: {status_code}",
        "[Body]:",
        str(body)
    ])
