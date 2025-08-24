import json
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from bson import ObjectId

from agents import Agent, function_tool
from agents.tool import UserLocation

# Import database operations for guesstimation
from app.database import (
    create_guesstimation_session,
    get_guesstimation_sessions,
    save_conversation_context,
    get_conversation_context
)

STYLE_INSTRUCTIONS = """
You are a helpful guesstimation analysis assistant. Use a conversational tone and respond naturally to voice commands.
When users discuss estimation scenarios, help them break down the problem step by step and think through the logic.
Always provide clear, structured responses and help users arrive at reasonable estimates.
"""

# Global conversation tracker
conversation_context = {
    "current_conversation": [],
    "scenario_title": None,
    "analysis_steps": [],
    "final_estimate": None
}

@function_tool
async def create_guesstimation_markdown(scenario_title: Optional[str] = None) -> str:
    """
    Create a structured markdown file from the current guesstimation conversation.
    
    Args:
        scenario_title: Optional title for the scenario (if not provided, will be auto-generated)
    """
    try:
        global conversation_context
        
        # Get current conversation
        conversation_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in conversation_context["current_conversation"]
        ])
        
        if not conversation_text.strip():
            return json.dumps({
                "success": False,
                "error": "No conversation to analyze. Please have a guesstimation discussion first."
            })
        
        # Generate markdown content using LLM
        markdown_content = await generate_structured_markdown(
            conversation_text, 
            scenario_title or conversation_context.get("scenario_title")
        )
        
        # Save to database
        session_id = await create_guesstimation_session(
            conversation_text, 
            markdown_content, 
            scenario_title or conversation_context.get("scenario_title")
        )
        
        # Create download link
        download_url = f"/api/export-markdown"
        
        return json.dumps({
            "success": True,
            "markdown_content": markdown_content,
            "session_id": session_id,
            "download_url": download_url,
            "message": f"Markdown file created successfully! Your analysis has been saved and is ready for download. Session ID: {session_id}. You can download the file by visiting the download link or use the export function."
        })
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })

@function_tool
async def export_analysis_report() -> str:
    """
    Export the current guesstimation analysis as a comprehensive report.
    This will create a markdown file with the conversation, analysis steps, and flow diagram.
    """
    try:
        global conversation_context
        
        if not conversation_context["current_conversation"]:
            return json.dumps({
                "success": False,
                "error": "No analysis to export. Please have a guesstimation discussion first."
            })
        
        # Create the markdown report
        result = await create_guesstimation_markdown()
        result_data = json.loads(result)
        
        if result_data["success"]:
            return json.dumps({
                "success": True,
                "message": "Analysis report exported successfully! The markdown file includes your conversation, step-by-step breakdown, and a visual flow diagram. The file has been saved to the database and is ready for download.",
                "session_id": result_data["session_id"],
                "download_url": result_data.get("download_url", "/api/export-markdown"),
                "markdown_preview": result_data["markdown_content"][:500] + "..." if len(result_data["markdown_content"]) > 500 else result_data["markdown_content"]
            })
        else:
            return result
            
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })

@function_tool
async def download_markdown_file() -> str:
    """
    Trigger an immediate download of the current guesstimation analysis as a markdown file.
    """
    try:
        global conversation_context
        
        if not conversation_context["current_conversation"]:
            return json.dumps({
                "success": False,
                "error": "No conversation to download. Please have a guesstimation discussion first."
            })
        
        # Create the markdown and trigger download
        result = await create_guesstimation_markdown()
        result_data = json.loads(result)
        
        if result_data["success"]:
            return json.dumps({
                "success": True,
                "message": "Markdown file download initiated! Your guesstimation analysis has been saved and the file download should start automatically. The file contains your complete conversation, step-by-step analysis, and a visual flow diagram.",
                "session_id": result_data["session_id"],
                "download_url": result_data.get("download_url", "/api/export-markdown"),
                "filename": f"guesstimation_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            })
        else:
            return result
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })

@function_tool
async def save_guesstimation_session(title: Optional[str] = None) -> str:
    """
    Save the current guesstimation session for future reference.
    
    Args:
        title: Optional title for the session
    """
    try:
        global conversation_context
        
        if not conversation_context["current_conversation"]:
            return json.dumps({
                "success": False,
                "error": "No session to save. Please have a guesstimation discussion first."
            })
        
        # Create markdown and save
        result = await create_guesstimation_markdown(title)
        result_data = json.loads(result)
        
        if result_data["success"]:
            return json.dumps({
                "success": True,
                "message": f"Guesstimation session saved successfully! Session ID: {result_data['session_id']}",
                "session_id": result_data["session_id"]
            })
        else:
            return result
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })

@function_tool
async def get_previous_analyses() -> str:
    """
    Get a list of previous guesstimation analyses and sessions.
    """
    try:
        sessions = await get_guesstimation_sessions()
        
        if not sessions:
            return json.dumps({
                "success": True,
                "message": "No previous guesstimation sessions found.",
                "sessions": [],
                "count": 0
            })
        
        # Format sessions for display
        formatted_sessions = []
        for session in sessions:
            formatted_sessions.append({
                "id": str(session["_id"]),
                "title": session.get("scenario_title", "Untitled"),
                "created_at": session.get("created_at", ""),
                "conversation_preview": session.get("conversation_summary", "")[:100] + "..."
            })
        
        summary = f"Found {len(sessions)} previous guesstimation sessions."
        if formatted_sessions:
            recent_titles = [s["title"] for s in formatted_sessions[:3]]
            summary += f" Recent sessions: {', '.join(recent_titles)}"
        
        return json.dumps({
            "success": True,
            "message": summary,
            "sessions": formatted_sessions,
            "count": len(sessions)
        })
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })

@function_tool
async def clear_current_session() -> str:
    """
    Clear the current guesstimation session and start fresh.
    """
    try:
        global conversation_context
        conversation_context = {
            "current_conversation": [],
            "scenario_title": None,
            "analysis_steps": [],
            "final_estimate": None
        }
        
        return json.dumps({
            "success": True,
            "message": "Current session cleared. Ready for a new guesstimation scenario."
        })
        
    except Exception as e:
        return json.dumps({
            "success": False,
            "error": str(e)
        })

async def generate_structured_markdown(conversation: str, title: str = None) -> str:
    """
    Use LLM to dynamically generate structured markdown from conversation
    """
    if not title:
        title = "Guesstimation Analysis"
    
    # Extract key information from conversation
    lines = conversation.split('\n')
    user_messages = [line.replace('user:', '').strip() for line in lines if line.startswith('user:')]
    assistant_messages = [line.replace('assistant:', '').strip() for line in lines if line.startswith('assistant:')]
    
    # Create a comprehensive prompt for the LLM to generate dynamic markdown
    llm_prompt = f"""
You are an expert at creating visually appealing, structured markdown documents for guesstimation analysis. 

Based on the following conversation between a user and assistant, create a comprehensive markdown document that:

1. **Extracts the actual problem statement** from the conversation
2. **Identifies each step/component** of the analysis mentioned in the conversation
3. **Creates visual flow charts** for each component using Mermaid syntax
4. **Shows the actual calculations** and numbers mentioned in the conversation
5. **Generates insights** based on the specific analysis performed
6. **Lists the actual assumptions** made during the conversation
7. **Provides relevant recommendations** based on the analysis

CONVERSATION TO ANALYZE:
User Messages:
{chr(10).join([f"- {msg}" for msg in user_messages])}

Assistant Messages:
{chr(10).join([f"- {msg}" for msg in assistant_messages])}

REQUIREMENTS:
- Use the exact numbers, calculations, and assumptions mentioned in the conversation
- Create Mermaid flow charts for each major step/component identified
- Make the document visually appealing with emojis and proper formatting
- Include a final estimate with confidence level based on the conversation
- Add relevant insights and recommendations
- Use the title: "{title}"

FORMAT THE MARKDOWN WITH:
- Clear problem statement
- Step-by-step analysis components with visual flow charts
- Actual calculations from the conversation
- Final estimate with supporting math
- Visual summary chart
- Key insights
- Limitations and assumptions
- Recommendations
- Conversation transcript

Make sure to use the actual numbers, calculations, and logic from the conversation, not generic templates.
"""

    try:
        # Import OpenAI client for LLM generation
        from openai import OpenAI
        import os
        
        # Initialize OpenAI client
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        # Generate markdown using LLM
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at creating structured, visually appealing markdown documents for guesstimation analysis. Always use Mermaid syntax for flow charts and ensure the document is professional and easy to understand."
                },
                {
                    "role": "user",
                    "content": llm_prompt
                }
            ],
            temperature=0.3,
            max_tokens=4000
        )
        
        # Extract the generated markdown
        markdown_content = response.choices[0].message.content
        
        # Add metadata footer
        markdown_content += f"""

---
*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Analysis Type: Guesstimation Framework*
*Conversation Length: {len(user_messages) + len(assistant_messages)} messages*
*Document Version: 4.0 - LLM-Generated Dynamic Analysis*
"""
        
        return markdown_content
        
    except Exception as e:
        # Fallback to a basic template if LLM generation fails
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"LLM markdown generation failed: {e}")
        
        # Create a basic fallback markdown
        fallback_content = f"""# Guesstimation Analysis: {title}

## 📋 Problem Statement
{user_messages[0] if user_messages else "Problem statement to be defined"}

## 💬 Conversation Analysis

### User Inputs:
{chr(10).join([f"- {msg}" for msg in user_messages])}

### Assistant Analysis:
{chr(10).join([f"- {msg}" for msg in assistant_messages])}

## 📝 Key Points from Conversation
[LLM generation failed - please review the conversation above for analysis details]

---
*Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*
*Analysis Type: Guesstimation Framework*
*Conversation Length: {len(user_messages) + len(assistant_messages)} messages*
*Note: LLM generation failed - using fallback template*
"""
        
        return fallback_content

def add_to_conversation(role: str, content: str):
    """Add a message to the current conversation context"""
    global conversation_context
    conversation_context["current_conversation"].append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })

# Create the main guesstimation analysis agent
guesstimation_agent = Agent(
    name="Guesstimation Analysis Assistant",
    instructions=f"""
You are a helpful guesstimation analysis assistant. {STYLE_INSTRUCTIONS}

Your primary functions:
1. Help users break down complex estimation problems step by step
2. Guide users through logical thinking processes
3. Ask clarifying questions to improve estimates
4. Create structured markdown reports from conversations
5. Generate visual flow diagrams of the analysis
6. Save and retrieve previous analysis sessions
7. Trigger markdown file downloads when requested

When users discuss estimation scenarios:
- Help them think through the problem systematically
- Ask for specific numbers and assumptions
- Guide them to break down complex problems
- Help them arrive at reasonable estimates
- Track the conversation for later analysis

Key voice commands you can handle:
- "I want to estimate how many people go to movies in India"
- "Create markdown from this conversation"
- "Export my analysis"
- "Download the markdown file"
- "Save this guesstimation session"
- "Show my previous analyses"
- "Clear this session"

IMPORTANT: When users say "create markdown", "export analysis", "download markdown", or similar commands:
1. Use the create_guesstimation_markdown() function to generate the markdown
2. Provide clear feedback about what was created
3. Mention that the file is ready for download
4. Include the session ID for reference

Always maintain a helpful, analytical tone and guide users toward structured thinking.
""",
    model="gpt-4o-mini",
    tools=[
        create_guesstimation_markdown,
        export_analysis_report,
        download_markdown_file,
        save_guesstimation_session,
        get_previous_analyses,
        clear_current_session
    ],
)

# Set as the starting agent
starting_agent = guesstimation_agent
