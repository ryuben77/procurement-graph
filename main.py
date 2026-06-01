from fastapi import FastAPI
from app.database import engine
from app.models import Base

app = FastAPI()

Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "API is running"}
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Entity, Relationship

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/graph/{entity_id}")
def get_graph(entity_id: int, db: Session = Depends(get_db)):

    # 1. Get center node
    center = db.query(Entity).filter(Entity.id == entity_id).first()

    if not center:
        return {"error": "Entity not found"}

    # 2. Get outgoing relationships
    outgoing = db.query(Relationship).filter(Relationship.from_id == entity_id).all()

    # 3. Get incoming relationships
    incoming = db.query(Relationship).filter(Relationship.to_id == entity_id).all()

    # 4. Build node set (avoid duplicates)
    nodes = {}
    edges = []

    def add_node(e):
        nodes[e.id] = {
            "id": e.id,
            "name": e.name,
            "type": e.type
        }

    # Add center
    add_node(center)

    # Process outgoing edges
    for r in outgoing:
        target = db.query(Entity).filter(Entity.id == r.to_id).first()
        if target:
            add_node(target)
            edges.append({
                "from": r.from_id,
                "to": r.to_id,
                "type": r.relationship_type
            })

    # Process incoming edges
    for r in incoming:
        source = db.query(Entity).filter(Entity.id == r.from_id).first()
        if source:
            add_node(source)
            edges.append({
                "from": r.from_id,
                "to": r.to_id,
                "type": r.relationship_type
            })

    # 5. Return graph
    return {
        "center_node": nodes[center.id],
        "nodes": list(nodes.values()),
        "edges": edges
    }


from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models import Entity, Relationship

app = FastAPI()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/graph/{entity_id}")
def get_graph(entity_id: int, db: Session = Depends(get_db)):

    # 1. Get center node
    center = db.query(Entity).filter(Entity.id == entity_id).first()

    if not center:
        return {"error": "Entity not found"}

    # 2. Get ALL relationships in one pass
    relationships = db.query(Relationship).filter(
        (Relationship.from_id == entity_id) |
        (Relationship.to_id == entity_id)
    ).all()

    # 3. Collect all related entity IDs
    related_ids = {entity_id}

    for r in relationships:
        related_ids.add(r.from_id)
        related_ids.add(r.to_id)

    # 4. Fetch all entities in ONE query (big performance win)
    entities = db.query(Entity).filter(Entity.id.in_(related_ids)).all()

    entity_map = {
        e.id: {
            "id": e.id,
            "name": e.name,
            "type": e.type
        }
        for e in entities
    }

    # 5. Build edges
    edges = []

    for r in relationships:
        # safety check (prevents broken edges)
        if r.from_id in entity_map and r.to_id in entity_map:
            edges.append({
                "from": r.from_id,
                "to": r.to_id,
                "type": r.relationship_type
            })

    # 6. Ensure center node exists in map
    center_node = entity_map.get(center.id)

    # 7. Return graph
    return {
        "center_node": center_node,
        "nodes": list(entity_map.values()),
        "edges": edges
    }
