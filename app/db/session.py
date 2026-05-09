from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    echo=True  # shows SQL logs (good for learning)
)

SessionLocal  = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)