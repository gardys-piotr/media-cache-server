from app.db.session import Base, engine


async def init_db():
    """
    Create tables.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
