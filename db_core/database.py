"""
Core database management for async SQLAlchemy.
"""

from typing import AsyncGenerator, Optional
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine, create_async_engine, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import MetaData
from sqlalchemy.pool import NullPool


# Naming convention for constraints
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s"
}

# Create declarative base with naming convention
Base = declarative_base(metadata=MetaData(naming_convention=convention))


class DatabaseManager:
    """
    Async database manager with connection pooling and session management.
    
    Usage:
        db = DatabaseManager("postgresql+asyncpg://user:pass@localhost/db")
        
        async with db.session() as session:
            # Use session here
            pass
    """
    
    def __init__(
        self,
        database_url: str,
        echo: bool = False,
        pool_size: int = 10,
        max_overflow: int = 20,
        pool_pre_ping: bool = True,
        **engine_kwargs
    ):
        """
        Initialize database manager.
        
        Args:
            database_url: Database connection string
            echo: Enable SQL query logging
            pool_size: Size of connection pool
            max_overflow: Maximum overflow connections
            pool_pre_ping: Enable connection health checks
            **engine_kwargs: Additional engine arguments
        """
        self.database_url = database_url
        
        # For testing, use NullPool to avoid connection issues
        if "sqlite" in database_url:
            engine_kwargs["poolclass"] = NullPool
        
        self.engine: AsyncEngine = create_async_engine(
            database_url,
            echo=echo,
            pool_size=pool_size,
            max_overflow=max_overflow,
            pool_pre_ping=pool_pre_ping,
            **engine_kwargs
        )
        
        self.SessionLocal = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
    
    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Async context manager for database sessions.
        
        Yields:
            AsyncSession: Database session
        """
        async with self.SessionLocal() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
    
    async def create_tables(self) -> None:
        """Create all tables defined in Base metadata."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def drop_tables(self) -> None:
        """Drop all tables defined in Base metadata."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    
    async def close(self) -> None:
        """Close all database connections."""
        await self.engine.dispose()
    
    async def __aenter__(self):
        """Async context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.close()