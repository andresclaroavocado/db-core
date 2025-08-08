"""
Database health check utilities.
"""

from typing import Dict, Any
import time

from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy import text


async def health_check(engine: AsyncEngine) -> Dict[str, Any]:
    """
    Perform a database health check.
    
    Args:
        engine: Async SQLAlchemy engine
        
    Returns:
        Dict with health check results
    """
    start_time = time.time()
    
    try:
        async with engine.begin() as conn:
            # Simple query to test connectivity
            result = await conn.execute(text("SELECT 1 as health_check"))
            row = result.fetchone()
            
            if row and row[0] == 1:
                response_time = time.time() - start_time
                return {
                    "status": "healthy",
                    "response_time_ms": round(response_time * 1000, 2),
                    "database_url": str(engine.url).split("@")[-1] if "@" in str(engine.url) else str(engine.url),
                    "timestamp": time.time()
                }
            else:
                return {
                    "status": "unhealthy",
                    "error": "Unexpected query result",
                    "timestamp": time.time()
                }
                
    except Exception as e:
        return {
            "status": "unhealthy", 
            "error": str(e),
            "timestamp": time.time()
        }