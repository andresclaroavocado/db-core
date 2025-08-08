# DB-Core

Async SQLAlchemy core setup for PostgreSQL - Foundation library for async database operations.

## Features

- 🚀 **Async-first**: Built for modern async Python applications
- 🔧 **Connection pooling**: Efficient database connection management
- 📋 **Declarative base**: Pre-configured with naming conventions
- 🔍 **Health checks**: Built-in database connectivity monitoring
- 🎯 **Type-safe**: Full type hints throughout

## Installation

```bash
pip install db-core
```

## Quick Start

```python
import asyncio
from db_core import DatabaseManager, Base, health_check

async def main():
    # Create database manager
    db = DatabaseManager("postgresql+asyncpg://user:pass@localhost/db")
    
    # Check database health
    health = await health_check(db.engine)
    print(f"Database status: {health['status']}")
    
    # Use session
    async with db.session() as session:
        # Your database operations here
        pass
    
    # Clean up
    await db.close()

if __name__ == "__main__":
    asyncio.run(main())
```

## Usage

### DatabaseManager

The `DatabaseManager` class provides async session management with automatic connection pooling:

```python
from db_core import DatabaseManager

# Initialize with connection string
db = DatabaseManager(
    database_url="postgresql+asyncpg://user:pass@localhost/db",
    echo=True,  # Enable SQL logging
    pool_size=10,
    max_overflow=20
)

# Use as async context manager
async with db.session() as session:
    # Session automatically commits on success
    # or rolls back on exception
    pass
```

### Base Model

Use the pre-configured declarative base with naming conventions:

```python
from sqlalchemy import Column, Integer, String
from db_core import Base

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
```

### Health Checks

Monitor database connectivity:

```python
from db_core import health_check

async def check_db_health(db_manager):
    health = await health_check(db_manager.engine)
    return {
        "status": health["status"],
        "response_time": health.get("response_time_ms"),
        "error": health.get("error")
    }
```

## Configuration

### Connection Strings

- **PostgreSQL**: `postgresql+asyncpg://user:pass@localhost/db`
- **SQLite** (testing): `sqlite+aiosqlite:///./test.db`

### Environment Variables

```bash
DATABASE_URL=postgresql+asyncpg://user:pass@localhost/db
DB_ECHO=false
DB_POOL_SIZE=10
DB_MAX_OVERFLOW=20
```

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black .
ruff check .

# Type checking
mypy .
```

## License

MIT