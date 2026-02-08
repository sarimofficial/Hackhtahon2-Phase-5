import asyncio
from app.database import async_session
from app.services import task_service

async def test():
    try:
        async with async_session() as session:
            print("Session created successfully")
            tasks = await task_service.get_tasks(session, '0xHNRHzfdmygFWnpF2usv9rkW4ftzQQ4')
            print(f"Tasks retrieved: {len(tasks)} tasks")
            print(f"Tasks: {tasks}")
    except Exception as e:
        print(f"Error: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test())
