"""
Database operations for guesstimation analysis
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from bson import ObjectId
import motor.motor_asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database connection
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "guesstimation_analysis")

print(f"Using database: {DATABASE_NAME}")
print(f"Using MongoDB URI: {MONGODB_URI}")

# Initialize database connection
client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URI)
db = client[DATABASE_NAME]

# Flag to track if indexes have been created
_indexes_created = False

# Default user ID for demo purposes (in production, this would come from authentication)
DEFAULT_USER_ID = "507f1f77bcf86cd799439011"  # Valid 24-character hex string

async def get_db():
    """Get database instance and ensure indexes are created"""
    global _indexes_created
    if not _indexes_created:
        await initialize_database()
        _indexes_created = True
    return db

def utcnow():
    """Get current UTC time"""
    return datetime.utcnow()

def serialize_document(doc: dict) -> dict:
    """Convert MongoDB document to JSON-serializable format"""
    if not doc:
        return doc
    
    serialized = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            serialized[key] = str(value)
        elif isinstance(value, datetime):
            serialized[key] = value.isoformat()
        else:
            serialized[key] = value
    
    return serialized

def get_user_id(user_id: str = None) -> str:
    """Get a valid user ID, creating one if needed"""
    if user_id and len(user_id) == 24 and all(c in '0123456789abcdef' for c in user_id.lower()):
        return user_id
    return DEFAULT_USER_ID

async def initialize_database():
    """Initialize database with indexes for guesstimation sessions"""
    try:
        # Create indexes for guesstimation_sessions collection
        await db.guesstimation_sessions.create_index([
            ("user_id", 1),
            ("created_at", -1)
        ])
        
        await db.guesstimation_sessions.create_index([
            ("scenario_title", "text"),
            ("conversation_summary", "text")
        ])
        
        # Create indexes for conversation_context collection
        await db.conversation_context.create_index([
            ("user_id", 1),
            ("session_id", 1)
        ])
        
        print("Database indexes created successfully")
        
    except Exception as e:
        print(f"Error creating database indexes: {e}")

async def create_guesstimation_session(conversation_summary: str, markdown_content: str, 
                                     scenario_title: str = None, user_id: str = None) -> str:
    """Create a new guesstimation session"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Prepare session data
        session_data = {
            "user_id": valid_user_id,
            "scenario_title": scenario_title or "Untitled Scenario",
            "conversation_summary": conversation_summary,
            "markdown_content": markdown_content,
            "created_at": utcnow(),
            "updated_at": utcnow()
        }
        
        # Insert into database
        result = await db.guesstimation_sessions.insert_one(session_data)
        
        print(f"Created guesstimation session: {result.inserted_id}")
        return str(result.inserted_id)
        
    except Exception as e:
        print(f"Error creating guesstimation session: {e}")
        raise

async def get_guesstimation_sessions(user_id: str = None, limit: int = 50) -> List[Dict]:
    """Get guesstimation sessions for a user"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Query sessions
        cursor = db.guesstimation_sessions.find(
            {"user_id": valid_user_id}
        ).sort("created_at", -1).limit(limit)
        
        sessions = await cursor.to_list(length=limit)
        
        # Serialize documents
        serialized_sessions = [serialize_document(session) for session in sessions]
        
        return serialized_sessions
        
    except Exception as e:
        print(f"Error getting guesstimation sessions: {e}")
        return []

async def get_guesstimation_session_by_id(session_id: str, user_id: str = None) -> Optional[Dict]:
    """Get a specific guesstimation session by ID"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Validate ObjectId
        if not ObjectId.is_valid(session_id):
            return None
        
        # Query session
        session = await db.guesstimation_sessions.find_one({
            "_id": ObjectId(session_id),
            "user_id": valid_user_id
        })
        
        if session:
            return serialize_document(session)
        
        return None
        
    except Exception as e:
        print(f"Error getting guesstimation session: {e}")
        return None

async def update_guesstimation_session(session_id: str, updates: Dict, user_id: str = None) -> bool:
    """Update a guesstimation session"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Validate ObjectId
        if not ObjectId.is_valid(session_id):
            return False
        
        # Prepare update data
        update_data = {
            **updates,
            "updated_at": utcnow()
        }
        
        # Update session
        result = await db.guesstimation_sessions.update_one(
            {
                "_id": ObjectId(session_id),
                "user_id": valid_user_id
            },
            {"$set": update_data}
        )
        
        return result.modified_count > 0
        
    except Exception as e:
        print(f"Error updating guesstimation session: {e}")
        return False

async def delete_guesstimation_session(session_id: str, user_id: str = None) -> bool:
    """Delete a guesstimation session"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Validate ObjectId
        if not ObjectId.is_valid(session_id):
            return False
        
        # Delete session
        result = await db.guesstimation_sessions.delete_one({
            "_id": ObjectId(session_id),
            "user_id": valid_user_id
        })
        
        return result.deleted_count > 0
        
    except Exception as e:
        print(f"Error deleting guesstimation session: {e}")
        return False

async def save_conversation_context(user_id: str, session_id: str, context: Dict) -> bool:
    """Save conversation context for a session"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Prepare context data
        context_data = {
            "user_id": valid_user_id,
            "session_id": session_id,
            "context": context,
            "created_at": utcnow(),
            "updated_at": utcnow()
        }
        
        # Upsert context (update if exists, insert if not)
        await db.conversation_context.update_one(
            {
                "user_id": valid_user_id,
                "session_id": session_id
            },
            {"$set": context_data},
            upsert=True
        )
        
        return True
        
    except Exception as e:
        print(f"Error saving conversation context: {e}")
        return False

async def get_conversation_context(user_id: str, session_id: str) -> Optional[Dict]:
    """Get conversation context for a session"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Query context
        context_doc = await db.conversation_context.find_one({
            "user_id": valid_user_id,
            "session_id": session_id
        })
        
        if context_doc:
            return serialize_document(context_doc)
        
        return None
        
    except Exception as e:
        print(f"Error getting conversation context: {e}")
        return None

async def search_guesstimation_sessions(query: str, user_id: str = None, limit: int = 20) -> List[Dict]:
    """Search guesstimation sessions by text"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Text search
        cursor = db.guesstimation_sessions.find({
            "user_id": valid_user_id,
            "$text": {"$search": query}
        }).sort("score", {"$meta": "textScore"}).limit(limit)
        
        sessions = await cursor.to_list(length=limit)
        
        # Serialize documents
        serialized_sessions = [serialize_document(session) for session in sessions]
        
        return serialized_sessions
        
    except Exception as e:
        print(f"Error searching guesstimation sessions: {e}")
        return []

async def get_guesstimation_statistics(user_id: str = None) -> Dict:
    """Get statistics about guesstimation sessions"""
    try:
        # Get valid user ID
        valid_user_id = get_user_id(user_id)
        
        # Get total count
        total_sessions = await db.guesstimation_sessions.count_documents({
            "user_id": valid_user_id
        })
        
        # Get sessions by month (last 6 months)
        six_months_ago = utcnow() - timedelta(days=180)
        recent_sessions = await db.guesstimation_sessions.count_documents({
            "user_id": valid_user_id,
            "created_at": {"$gte": six_months_ago}
        })
        
        # Get most recent session
        latest_session = await db.guesstimation_sessions.find_one(
            {"user_id": valid_user_id},
            sort=[("created_at", -1)]
        )
        
        stats = {
            "total_sessions": total_sessions,
            "recent_sessions": recent_sessions,
            "latest_session_date": latest_session["created_at"].isoformat() if latest_session else None
        }
        
        return stats
        
    except Exception as e:
        print(f"Error getting guesstimation statistics: {e}")
        return {
            "total_sessions": 0,
            "recent_sessions": 0,
            "latest_session_date": None
        }

# Legacy functions for backward compatibility (if needed)
async def create_application_with_dedup(application_data: dict, user_id: str = None) -> dict:
    """Legacy function - now redirects to guesstimation session creation"""
    print("Warning: create_application_with_dedup is deprecated. Use create_guesstimation_session instead.")
    return {
        "application_id": "legacy",
        "message": "This function is deprecated. Please use guesstimation functions instead.",
        "updated": False
    }

async def update_application_status(app_id: str, status_stage: str, user_id: str = None) -> bool:
    """Legacy function - now returns False"""
    print("Warning: update_application_status is deprecated.")
    return False

async def add_note_to_application(app_id: str, note: str, user_id: str = None) -> str:
    """Legacy function - now returns empty string"""
    print("Warning: add_note_to_application is deprecated.")
    return ""

async def schedule_followup(app_id: str, due_at: str, channel: str = "email", note: str = None, user_id: str = None) -> str:
    """Legacy function - now returns empty string"""
    print("Warning: schedule_followup is deprecated.")
    return ""

async def search_applications(criteria: dict, user_id: str = None) -> List[Dict]:
    """Legacy function - now returns empty list"""
    print("Warning: search_applications is deprecated.")
    return []

async def get_application_summary(user_id: str = None) -> Dict:
    """Legacy function - now returns empty dict"""
    print("Warning: get_application_summary is deprecated.")
    return {}

async def find_application_by_reference(application_ref: str, user_id: str = None) -> Optional[Dict]:
    """Legacy function - now returns None"""
    print("Warning: find_application_by_reference is deprecated.")
    return None
