from mcp.server.fastmcp import FastMCP
import asyncpg
from db import get_db_pool, init_db, close_db_pool
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    print("Starting MCP server...")
    await init_db()
    yield
    print("Shutting down MCP server...")
    await close_db_pool()

mcp = FastMCP("Postgres Database Server", lifespan=lifespan)

@mcp.tool()
async def add_user(name: str, email: str) -> str:
    pool = await get_db_pool()
    try:
        async with pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO users (name, email) VALUES ($1, $2)",
                name, email
            )
        return f"User {name} added successfully."
    except asyncpg.UniqueViolationError:
        return f"Error: The email {email} already exists."

@mcp.tool()
async def get_user(name: str) -> str:
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT email FROM users WHERE name = $1",
            name
        )
        return f"Email for {name}: {row['email']}" if row else "User not found."

@mcp.tool()
async def list_users() -> str:
    pool = await get_db_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("SELECT id, name, email FROM users")

    if not rows:
        return "No users found."

    return "\n".join([f"{r['id']}. {r['name']} ({r['email']})" for r in rows])
