"""Knowledge graph engine for SyntheticMemory."""

import sqlite3
import json
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime
from pathlib import Path

from .entities import Entity, EntityType, Project, Person, File, Concept, Event, Task


class KnowledgeGraph:
    """SQLite-based knowledge graph for personal memory."""
    
    def __init__(self, db_path: str = "~/.synmem/memory.db"):
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._init_tables()
    
    def _init_tables(self):
        """Initialize database tables."""
        cursor = self.conn.cursor()
        
        # Entities table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entities (
                entity_id TEXT PRIMARY KEY,
                entity_type TEXT NOT NULL,
                name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                data TEXT NOT NULL
            )
        """)
        
        # Relations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS relations (
                relation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_id TEXT NOT NULL,
                target_id TEXT NOT NULL,
                relation_type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                metadata TEXT,
                FOREIGN KEY (source_id) REFERENCES entities(entity_id),
                FOREIGN KEY (target_id) REFERENCES entities(entity_id)
            )
        """)
        
        # Events timeline
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS timeline (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                source TEXT NOT NULL,
                action TEXT NOT NULL,
                entity_id TEXT,
                metadata TEXT,
                FOREIGN KEY (entity_id) REFERENCES entities(entity_id)
            )
        """)
        
        # Full-text search for entities
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS entity_search USING fts5(
                entity_id,
                name,
                content,
                content_rowid=rowid
            )
        """)
        
        self.conn.commit()
    
    def add_entity(self, entity: Entity) -> str:
        """Add an entity to the graph."""
        cursor = self.conn.cursor()
        
        cursor.execute(
            """
            INSERT OR REPLACE INTO entities 
            (entity_id, entity_type, name, created_at, updated_at, data)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                entity.entity_id,
                entity.entity_type.value,
                entity.name,
                entity.created_at.isoformat(),
                entity.updated_at.isoformat(),
                json.dumps(entity.to_dict()),
            )
        )
        
        # Update search index
        content = json.dumps(entity.to_dict())
        cursor.execute(
            """
            INSERT OR REPLACE INTO entity_search (entity_id, name, content)
            VALUES (?, ?, ?)
            """,
            (entity.entity_id, entity.name, content)
        )
        
        self.conn.commit()
        return entity.entity_id
    
    def get_entity(self, entity_id: str) -> Optional[Entity]:
        """Retrieve an entity by ID."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM entities WHERE entity_id = ?",
            (entity_id,)
        )
        row = cursor.fetchone()
        
        if row:
            return self._row_to_entity(row)
        return None
    
    def find_entities(self, entity_type: Optional[EntityType] = None,
                      name_pattern: Optional[str] = None,
                      limit: int = 50) -> List[Entity]:
        """Find entities by type or name pattern."""
        cursor = self.conn.cursor()
        
        query = "SELECT * FROM entities WHERE 1=1"
        params = []
        
        if entity_type:
            query += " AND entity_type = ?"
            params.append(entity_type.value)
        
        if name_pattern:
            query += " AND name LIKE ?"
            params.append(f"%{name_pattern}%")
        
        query += " ORDER BY updated_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        return [self._row_to_entity(row) for row in rows]
    
    def search(self, query: str, limit: int = 20) -> List[Tuple[Entity, float]]:
        """Full-text search across all entities."""
        cursor = self.conn.cursor()
        
        cursor.execute(
            """
            SELECT e.*, rank FROM entities e
            JOIN entity_search s ON e.entity_id = s.entity_id
            WHERE entity_search MATCH ?
            ORDER BY rank
            LIMIT ?
            """,
            (query, limit)
        )
        
        results = []
        for row in cursor.fetchall():
            entity = self._row_to_entity(row)
            rank = row['rank'] if 'rank' in row.keys() else 0.0
            results.append((entity, rank))
        
        return results
    
    def add_relation(self, source_id: str, target_id: str, 
                     relation_type: str, metadata: Optional[Dict] = None):
        """Add a relation between two entities."""
        cursor = self.conn.cursor()
        
        cursor.execute(
            """
            INSERT INTO relations (source_id, target_id, relation_type, metadata)
            VALUES (?, ?, ?, ?)
            """,
            (source_id, target_id, relation_type, json.dumps(metadata) if metadata else None)
        )
        
        self.conn.commit()
    
    def get_relations(self, entity_id: str, 
                      relation_type: Optional[str] = None) -> List[Dict]:
        """Get all relations for an entity."""
        cursor = self.conn.cursor()
        
        query = """
            SELECT r.*, e.name as target_name, e.entity_type as target_type
            FROM relations r
            JOIN entities e ON r.target_id = e.entity_id
            WHERE r.source_id = ?
        """
        params = [entity_id]
        
        if relation_type:
            query += " AND r.relation_type = ?"
            params.append(relation_type)
        
        cursor.execute(query, params)
        
        relations = []
        for row in cursor.fetchall():
            relations.append({
                "relation_type": row["relation_type"],
                "target_id": row["target_id"],
                "target_name": row["target_name"],
                "target_type": row["target_type"],
                "metadata": json.loads(row["metadata"]) if row["metadata"] else {},
            })
        
        return relations
    
    def add_timeline_event(self, source: str, action: str, 
                          entity_id: Optional[str] = None,
                          metadata: Optional[Dict] = None):
        """Add an event to the timeline."""
        cursor = self.conn.cursor()
        
        cursor.execute(
            """
            INSERT INTO timeline (source, action, entity_id, metadata)
            VALUES (?, ?, ?, ?)
            """,
            (source, action, entity_id, json.dumps(metadata) if metadata else None)
        )
        
        self.conn.commit()
    
    def get_timeline(self, start: Optional[datetime] = None,
                     end: Optional[datetime] = None,
                     limit: int = 100) -> List[Dict]:
        """Get timeline events."""
        cursor = self.conn.cursor()
        
        query = """
            SELECT t.*, e.name as entity_name
            FROM timeline t
            LEFT JOIN entities e ON t.entity_id = e.entity_id
            WHERE 1=1
        """
        params = []
        
        if start:
            query += " AND t.timestamp >= ?"
            params.append(start.isoformat())
        
        if end:
            query += " AND t.timestamp <= ?"
            params.append(end.isoformat())
        
        query += " ORDER BY t.timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        
        events = []
        for row in cursor.fetchall():
            events.append({
                "timestamp": row["timestamp"],
                "source": row["source"],
                "action": row["action"],
                "entity_id": row["entity_id"],
                "entity_name": row["entity_name"],
                "metadata": json.loads(row["metadata"]) if row["metadata"] else {},
            })
        
        return events
    
    def get_recent_activity(self, days: int = 7) -> List[Dict]:
        """Get recent activity summary."""
        from datetime import timedelta
        start = datetime.utcnow() - timedelta(days=days)
        return self.get_timeline(start=start)
    
    def _row_to_entity(self, row) -> Entity:
        """Convert a database row to an entity."""
        data = json.loads(row["data"])
        entity_type = EntityType(row["entity_type"])
        
        # Create appropriate entity type
        if entity_type == EntityType.PROJECT:
            return Project(
                entity_type=entity_type,
                name=row["name"],
                entity_id=row["entity_id"],
                path=data.get("path", ""),
                language=data.get("language", ""),
                description=data.get("description", ""),
            )
        elif entity_type == EntityType.PERSON:
            return Person(
                entity_type=entity_type,
                name=row["name"],
                entity_id=row["entity_id"],
                email=data.get("email", ""),
            )
        elif entity_type == EntityType.FILE:
            return File(
                entity_type=entity_type,
                name=row["name"],
                entity_id=row["entity_id"],
                path=data.get("path", ""),
                file_type=data.get("file_type", ""),
            )
        elif entity_type == EntityType.CONCEPT:
            return Concept(
                entity_type=entity_type,
                name=row["name"],
                entity_id=row["entity_id"],
                occurrences=data.get("occurrences", 0),
            )
        else:
            return Entity(
                entity_type=entity_type,
                name=row["name"],
                entity_id=row["entity_id"],
            )
    
    def close(self):
        """Close the database connection."""
        self.conn.close()
