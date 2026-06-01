from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://appuser:password@localhost:5432/procurement"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
