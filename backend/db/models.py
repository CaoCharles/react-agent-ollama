"""
Database Models
資料庫模型與操作
"""
from sqlalchemy import Column, String, Text, Boolean, Integer, DateTime, ForeignKey, JSON
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid
import logging

from config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()


class Conversation(Base):
    """Conversation model"""
    __tablename__ = "conversations"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=True)
    model = Column(String(100), nullable=False, default="llama3.1:8b")
    tools_used = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    """Message model"""
    __tablename__ = "messages"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False)
    role = Column(String(20), nullable=False)  # user, assistant, tool
    content = Column(Text, nullable=False)
    react_trace = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    conversation = relationship("Conversation", back_populates="messages")
    tool_executions = relationship("ToolExecution", back_populates="message", cascade="all, delete-orphan")


class ToolExecution(Base):
    """Tool execution record"""
    __tablename__ = "tool_executions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    message_id = Column(String(36), ForeignKey("messages.id"), nullable=False)
    tool_name = Column(String(50), nullable=False)
    params = Column(Text, nullable=True)
    result = Column(JSON, nullable=True)
    success = Column(Boolean, default=True)
    error = Column(Text, nullable=True)
    execution_time_ms = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    message = relationship("Message", back_populates="tool_executions")


# Database engine and session
engine = create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG)
async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables created")


async def get_session() -> AsyncSession:
    """Get database session"""
    async with async_session() as session:
        yield session


# Helper functions
async def save_conversation(
    conversation_id: str,
    title: str = None,
    model: str = None
) -> Dict[str, Any]:
    """Save or update a conversation"""
    async with async_session() as session:
        conversation = Conversation(
            id=conversation_id,
            title=title,
            model=model or settings.OLLAMA_MODEL
        )
        session.add(conversation)
        await session.commit()
        return {
            "id": conversation.id,
            "title": conversation.title,
            "model": conversation.model,
            "created_at": conversation.created_at.isoformat()
        }


async def save_message(
    conversation_id: str,
    user_message: str,
    assistant_message: str,
    react_trace: List[Dict] = None,
    model: str = None
):
    """Save user and assistant messages"""
    async with async_session() as session:
        # Check if conversation exists, create if not
        from sqlalchemy import select
        result = await session.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            conversation = Conversation(
                id=conversation_id,
                title=user_message[:50] + "..." if len(user_message) > 50 else user_message,
                model=model or settings.OLLAMA_MODEL
            )
            session.add(conversation)
        
        # Update tools used
        if react_trace:
            tools = list(set(
                step.get("tool") for step in react_trace 
                if step.get("type") == "action" and step.get("tool")
            ))
            conversation.tools_used = tools
        
        # Save user message
        user_msg = Message(
            conversation_id=conversation_id,
            role="user",
            content=user_message
        )
        session.add(user_msg)
        
        # Save assistant message
        assistant_msg = Message(
            conversation_id=conversation_id,
            role="assistant",
            content=assistant_message,
            react_trace=react_trace
        )
        session.add(assistant_msg)
        
        # Flush to get the generated IDs
        await session.flush()
        
        # Save tool executions
        if react_trace:
            for step in react_trace:
                if step.get("type") == "observation":
                    tool_exec = ToolExecution(
                        message_id=assistant_msg.id,
                        tool_name=step.get("tool", "unknown"),
                        params="",
                        result=step.get("result"),
                        success=step.get("success", True),
                        error=step.get("error"),
                        execution_time_ms=step.get("execution_time_ms")
                    )
                    session.add(tool_exec)
        
        await session.commit()


async def get_conversations(limit: int = 20, offset: int = 0) -> List[Dict[str, Any]]:
    """Get list of conversations"""
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(Conversation)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        conversations = result.scalars().all()
        
        return [
            {
                "id": c.id,
                "title": c.title,
                "model": c.model,
                "tools_used": c.tools_used,
                "created_at": c.created_at.isoformat(),
                "updated_at": c.updated_at.isoformat()
            }
            for c in conversations
        ]


async def get_conversation(conversation_id: str) -> Optional[Dict[str, Any]]:
    """Get conversation by ID"""
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            return None
        
        return {
            "id": conversation.id,
            "title": conversation.title,
            "model": conversation.model,
            "tools_used": conversation.tools_used,
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat()
        }


async def get_conversation_messages(conversation_id: str) -> List[Dict[str, Any]]:
    """Get messages for a conversation"""
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at)
        )
        messages = result.scalars().all()
        
        return [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "react_trace": m.react_trace,
                "created_at": m.created_at.isoformat()
            }
            for m in messages
        ]


async def delete_conversation(conversation_id: str) -> bool:
    """Delete a conversation"""
    async with async_session() as session:
        from sqlalchemy import select
        result = await session.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        
        if not conversation:
            return False
        
        await session.delete(conversation)
        await session.commit()
        return True
