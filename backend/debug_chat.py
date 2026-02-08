import asyncio
import json
from app.services.chat_service import get_chat_service
from app.database import get_session
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

async def test_chat():
    engine = create_async_engine("sqlite+aiosqlite:///f:/phaselll/backend/todos.db")
    SessionLocal = async_sessionmaker(engine)
    
    async with SessionLocal() as session:
        chat_service = get_chat_service()
        try:
            result = await chat_service.process_message(
                session=session,
                user_id="0xHNRHzfdmygFWnpF2usv9rkW4ftzQQ4",
                user_email="test@example.com",
                message="Add a task to buy groceries"
            )
            print("Result:", json.dumps(result, indent=2))
        except Exception as e:
            import traceback
            print(f"Error: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chat())
