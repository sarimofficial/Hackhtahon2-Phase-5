"""Chat orchestration service for AI chatbot."""

import json
import re
from typing import Dict, Any, Optional, List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from ..models.conversation import Conversation
from ..models.message import Message
from .cohere_service import get_cohere_service
from ..mcp_server import get_tool_definitions
from ..mcp_server.executor import execute_tool


class ChatService:
    """Orchestrates chat interactions with Cohere and tool execution."""

    def __init__(self):
        """Initialize chat service."""
        self.cohere_service = get_cohere_service()
        self.max_iterations = 1  # Per research.md Decision 3

    async def load_conversation_history(
        self,
        session: AsyncSession,
        conversation_id: UUID,
        limit: int = 50
    ) -> List[Dict[str, str]]:
        """
        Load conversation history for Cohere context.

        Args:
            session: Database session
            conversation_id: Conversation ID
            limit: Maximum messages to load (default: 50)

        Returns:
            List of messages in Cohere format [{"role": "USER", "message": "..."}]
        """
        # Query most recent messages in descending order
        result = await session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
        )
        messages = list(result.scalars().all())

        # Reverse to chronological order
        messages.reverse()

        # Format for Cohere (exclude the last message as it's the current one)
        chat_history = []
        for msg in messages[:-1] if messages else []:
            chat_history.append({
                "role": "USER" if msg.role == "user" else "CHATBOT",
                "message": msg.content
            })

        return chat_history

    def extract_tool_call(self, response_text: str) -> Optional[Dict[str, Any]]:
        """
        Extract tool call from Cohere response using strict JSON parsing.

        Per research.md Decision 2: Strict JSON block extraction with validation.

        Args:
            response_text: Cohere response text

        Returns:
            Tool call dict or None if no tool call found
        """
        # Look for JSON code block
        match = re.search(r'```json\s*\n(.*?)\n```', response_text, re.DOTALL)
        if not match:
            return None

        try:
            tool_call = json.loads(match.group(1))
            # Validate structure
            if "tool" in tool_call and "params" in tool_call:
                return tool_call
        except json.JSONDecodeError:
            return None

        return None

    async def process_message(
        self,
        session: AsyncSession,
        user_id: str,
        user_email: str,
        message: str,
        conversation_id: Optional[UUID] = None
    ) -> Dict[str, Any]:
        """
        Process a chat message with iterative tool execution.
        Handles both native tool calls and legacy JSON blocks.
        """
        # Get or create conversation
        if conversation_id:
            result = await session.execute(
                select(Conversation).where(
                    Conversation.id == conversation_id,
                    Conversation.user_id == user_id
                )
            )
            conversation = result.scalar_one_or_none()
            if not conversation:
                return {
                    "error": "Conversation not found",
                    "conversation_id": None,
                    "response": "I couldn't find that conversation. Let's start fresh!",
                    "tool_calls": []
                }
        else:
            conversation = Conversation(user_id=user_id)
            session.add(conversation)
            await session.commit()
            await session.refresh(conversation)

        # Save user message
        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=message
        )
        session.add(user_message)
        await session.commit()

        # Load conversation history
        chat_history = await self.load_conversation_history(session, conversation.id)
        tools = get_tool_definitions()

        # Iterative tool execution loop
        current_message = message
        iteration = 0
        tool_calls_log = []
        
        # System preamble to guide tool usage
        preamble = (
            "You are an AI Task Manager. Your goal is to help users manage their todo list. "
            "You have access to tools for adding, listing, updating, completing, and deleting tasks. "
            "When a user asks to perform a task action, call the appropriate tool immediately. "
            "If you need to execute multiple steps, you can call tools one after another. "
            "Always provide a helpful final response after tools have been executed."
        )

        while iteration < self.max_iterations:
            try:
                response = await self.cohere_service.client.chat(
                    model=self.cohere_service.model,
                    message=current_message,
                    chat_history=chat_history,
                    tools=tools,
                    preamble=preamble
                )
            except Exception as e:
                error_msg = f"Cohere Error: {str(e)}"
                error_message = Message(conversation_id=conversation.id, role="assistant", content=error_msg)
                session.add(error_message)
                await session.commit()
                return {"conversation_id": str(conversation.id), "response": error_msg, "tool_calls": tool_calls_log}

            response_text = response.text or ""

            # Check for native tool calls first (Robust modern approach)
            native_calls = getattr(response, 'tool_calls', [])
            
            # If no native calls, check for older JSON code blocks
            extracted_call = self.extract_tool_call(response_text)
            
            # Decide which calls to process
            calls_to_process = []
            if native_calls:
                for nc in native_calls:
                    calls_to_process.append({"tool": nc.name, "params": nc.parameters})
            elif extracted_call:
                calls_to_process.append(extracted_call)

            if not calls_to_process:
                # No more tools to call - save final response
                assistant_message = Message(
                    conversation_id=conversation.id,
                    role="assistant",
                    content=response_text,
                    tool_calls={"calls": tool_calls_log} if tool_calls_log else None
                )
                session.add(assistant_message)
                await session.commit()

                return {
                    "conversation_id": str(conversation.id),
                    "response": response_text,
                    "tool_calls": tool_calls_log
                }

            # Process the calls (take the first one for this iteration to maintain history stability)
            tool_call = calls_to_process[0]
            tool_name = tool_call.get("tool")
            tool_params = tool_call.get("params", {})

            tool_result = await execute_tool(
                tool_name=tool_name,
                params=tool_params,
                session=session,
                user_id=user_id
            )

            tool_calls_log.append({
                "tool": tool_name,
                "params": tool_params,
                "result": tool_result
            })

            # Update history for next iteration
            chat_history.append({"role": "CHATBOT", "message": response_text})
            current_message = f"Tool '{tool_name}' result: {json.dumps(tool_result)}"
            chat_history.append({"role": "USER", "message": current_message})

            iteration += 1

        final_response = "I've processed your request as much as I could. Please check your task list."
        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=final_response,
            tool_calls={"calls": tool_calls_log} if tool_calls_log else None
        )
        session.add(assistant_message)
        await session.commit()

        return {
            "conversation_id": str(conversation.id),
            "response": final_response,
            "tool_calls": tool_calls_log
        }


# Global instance
_chat_service: Optional[ChatService] = None


def get_chat_service() -> ChatService:
    """Get or create the global chat service instance."""
    global _chat_service
    if _chat_service is None:
        _chat_service = ChatService()
    return _chat_service
