from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter(prefix="/test", tags=["templates"])

templates = Jinja2Templates(directory="templates")


@router.get("/notifications", response_class=HTMLResponse)
async def notification_test_page(request: Request):
    """Serve the notification test page with WebSocket connection"""
    return templates.TemplateResponse(
        request=request,
        name="notification_test.html",
        context={}
    )
