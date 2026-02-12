from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from langchain_core.messages import HumanMessage, SystemMessage
from app.ai.schemas import ChatRequest, ChatResponse
from app.core.security import require_user
from app.ai.graph import app as graph
from typing import List
import shutil
import os
from datetime import datetime
import pytz


router = APIRouter()


@router.post("/", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest, current_user=9):
    try:

        now = datetime.now(pytz.timezone("Asia/Kolkata"))

        context_message = SystemMessage(
            content=f"SYSTEM_CONTEXT: The authenticated User ID is 9. "
            "Use this ID for 'user_id' in booking tools."
            f"- Current date: {now.strftime('%Y-%m-%d')}\n"
            f"- Current time: {now.strftime('%H:%M')}\n"
            "- Use the current date/time above to interpret words like "
            "'today', 'tomorrow', or 'next week'. and use date / time wherever and whenever required.\n"
        )

        config = {
            "configurable": {"thread_id": payload.thread_id},
            "recursion_limit": 15,
        }

        result = await graph.ainvoke(
            {
                "messages": [
                    context_message,
                    HumanMessage(content=payload.message),
                ]
            },
            config=config,
        )

        final_message = result["messages"][-1]

        return ChatResponse(
            response=final_message.content,
            thread_id=payload.thread_id,
        )

    except Exception as e:
        print(f"AI Chat Error: {str(e)}")
        import traceback

        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/analyze")
async def analyze_damage_endpoint(
    thread_id: str = Form(...),
    message: str = Form("Analyze these images for damage"),
    files: List[UploadFile] = File(...),
):
    try:
        saved_paths = []

        for file in files:
            file_path = os.path.join(UPLOAD_DIR, file.filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            saved_paths.append(file_path)

        config = {"configurable": {"thread_id": thread_id}}

        input_state = {
            "messages": [HumanMessage(content=message)],
            "images": saved_paths,
        }

        result = await graph.ainvoke(input_state, config=config)

        final_message = result["messages"][-1].content

        return {
            "response": final_message,
            "processed_images": saved_paths,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
