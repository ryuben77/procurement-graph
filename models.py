from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class Entity(Base):
    __tablename__ = "entities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    type = Column(String)

class Relationship(Base):
    __tablename__ = "relationships"

    id = Column(Integer, primary_key=True, index=True)
    from_id = Column(Integer, ForeignKey("entities.id"))
    to_id = Column(Integer, ForeignKey("entities.id"))
    relationship_type = Column(String)
