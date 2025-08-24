import time
from collections.abc import AsyncIterator
from logging import getLogger
from typing import Any, Dict

from agents import Runner, trace
from agents.voice import (
    TTSModelSettings,
    VoicePipeline,
    VoicePipelineConfig,
    VoiceWorkflowBase,
)
from app.agent_config import starting_agent, add_to_conversation
from app.utils import (
    WebsocketHelper,
    concat_audio_chunks,
    extract_audio_chunk,
    is_audio_complete,
    is_new_audio_chunk,
    is_new_text_message,
    is_sync_message,
    is_text_output,
    process_inputs,
)
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.requests import Request
import json
import os
from datetime import datetime


from dotenv import load_dotenv

# When .env file is present, it will override the environment variables
load_dotenv(dotenv_path="../.env", override=True)

app = FastAPI()

logger = getLogger(__name__)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Workflow(VoiceWorkflowBase):
    def __init__(self, connection: WebsocketHelper):
        self.connection = connection

    async def run(self, input_text: str) -> AsyncIterator[str]:
        # Track user input in conversation context
        add_to_conversation("user", input_text)
        
        conversation_history, latest_agent = await self.connection.show_user_input(
            input_text
        )

        output = Runner.run_streamed(
            latest_agent,
            conversation_history,
        )

        # Collect assistant response for tracking
        assistant_response = ""
        
        async for event in output.stream_events():
            await self.connection.handle_new_item(event)

            if is_text_output(event):
                assistant_response += event.data.delta  # type: ignore
                yield event.data.delta  # type: ignore

        # Track assistant response in conversation context
        if assistant_response.strip():
            add_to_conversation("assistant", assistant_response.strip())

        await self.connection.text_output_complete(output, is_done=True)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    with trace("Voice Agent Chat"):
        await websocket.accept()
        connection = WebsocketHelper(websocket, [], starting_agent)
        audio_buffer = []

        workflow = Workflow(connection)
        while True:
            try:
                message = await websocket.receive_json()
            except WebSocketDisconnect:
                print("Client disconnected")
                return

            # Handle text based messages
            if is_sync_message(message):
                connection.history = message["inputs"]
                if message.get("reset_agent", False):
                    connection.latest_agent = starting_agent
            elif is_new_text_message(message):
                user_input = process_inputs(message, connection)
                async for new_output_tokens in workflow.run(user_input):
                    await connection.stream_response(new_output_tokens, is_text=True)

            # Handle a new audio chunk
            elif is_new_audio_chunk(message):
                audio_buffer.append(extract_audio_chunk(message))

            # Send full audio to the agent
            elif is_audio_complete(message):
                start_time = time.perf_counter()

                def transform_data(data):
                    nonlocal start_time
                    if start_time:
                        print(
                            f"Time taken to first byte: {time.perf_counter() - start_time}s"
                        )
                        start_time = None
                    return data

                audio_input = concat_audio_chunks(audio_buffer)
                output = await VoicePipeline(
                    workflow=workflow,
                    config=VoicePipelineConfig(
                        tts_settings=TTSModelSettings(
                            buffer_size=512, transform_data=transform_data
                        )
                    ),
                ).run(audio_input)
                async for event in output.stream():
                    await connection.send_audio_chunk(event)

                audio_buffer = []  # reset the audio buffer


@app.post("/api/export-markdown")
async def export_markdown(request: Request):
    """Export markdown file - either generate new or download existing by session ID"""
    try:
        from app.agent_config import conversation_context, generate_structured_markdown
        from app.database import create_guesstimation_session, get_guesstimation_session_by_id
        
        # Parse request body
        body = await request.json()
        session_id = body.get("session_id") if body else None
        
        if session_id:
            # Download existing markdown by session ID
            session = await get_guesstimation_session_by_id(session_id)
            if not session:
                raise HTTPException(status_code=404, detail="Session not found")
            
            markdown_content = session["markdown_content"]
            scenario_title = session.get("scenario_title", "Guesstimation Analysis")
            filename = f"guesstimation_analysis_{session_id}.md"
        else:
            # Generate new markdown from current conversation
            conversation_text = "\n".join([
                f"{msg['role']}: {msg['content']}" 
                for msg in conversation_context["current_conversation"]
            ])
            
            if not conversation_text.strip():
                raise HTTPException(status_code=400, detail="No conversation to export")
            
            # Generate markdown content
            markdown_content = await generate_structured_markdown(
                conversation_text, 
                conversation_context.get("scenario_title")
            )
            
            # Save to database
            session_id = await create_guesstimation_session(
                conversation_text, 
                markdown_content, 
                conversation_context.get("scenario_title")
            )
            
            scenario_title = conversation_context.get("scenario_title", "Guesstimation Analysis")
            filename = f"guesstimation_analysis_{session_id}.md"
        
        # Create temporary directory if it doesn't exist
        import tempfile
        temp_dir = tempfile.gettempdir()
        
        # Create temporary file
        filepath = os.path.join(temp_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(markdown_content)
            
            logger.info(f"Markdown file created successfully at: {filepath}")
            
            return FileResponse(
                path=filepath,
                filename=filename,
                media_type='text/markdown',
                headers={
                    'Content-Disposition': f'attachment; filename="{filename}"',
                    'X-Session-ID': session_id
                }
            )
        except Exception as file_error:
            logger.error(f"Error creating file {filepath}: {file_error}")
            # Fallback: return markdown content directly
            return Response(
                content=markdown_content,
                media_type='text/markdown',
                headers={
                    'Content-Disposition': f'attachment; filename="{filename}"',
                    'X-Session-ID': session_id
                }
            )
        
    except Exception as e:
        logger.error(f"Error exporting markdown: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/markdown/{session_id}")
async def get_markdown(session_id: str):
    """Get markdown content for a specific session"""
    try:
        from app.database import get_guesstimation_session_by_id
        
        session = await get_guesstimation_session_by_id(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return {
            "success": True,
            "session_id": session_id,
            "markdown_content": session["markdown_content"],
            "scenario_title": session["scenario_title"],
            "created_at": session["created_at"]
        }
        
    except Exception as e:
        logger.error(f"Error getting markdown: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sessions")
async def get_sessions():
    """Get all guesstimation sessions"""
    try:
        from app.database import get_guesstimation_sessions
        
        sessions = await get_guesstimation_sessions()
        return {
            "success": True,
            "sessions": sessions,
            "count": len(sessions)
        }
        
    except Exception as e:
        logger.error(f"Error getting sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
