import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
pool = None

async def init_db():
    global pool
    # Create the pool
    pool = await asyncpg.create_pool(DATABASE_URL)
    
    # Initialize table
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL
            )
        """)

async def get_db_pool():
    return pool

async def close_db_pool():
    global pool
    if pool:
        await pool.close()