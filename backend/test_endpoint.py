from fastapi import FastAPI, Depends
from app.database import get_session
from app.middleware.auth import verify_token
from sqlalchemy.ext.asyncio import AsyncSession

app = FastAPI()

@app.get("/test-db")
async def test_db(session: AsyncSession = Depends(get_session)):
    return {"status": "db works"}

@app.get("/test-auth")
async def test_auth(token = Depends(verify_token)):
    return {"status": "auth works", "user": token.user_id}
