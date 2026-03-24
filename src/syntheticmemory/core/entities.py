"""Entity definitions for SyntheticMemory."""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid


class EntityType(Enum):
    """Types of entities in the knowledge graph."""
    PROJECT = "project"
    PERSON = "person"
    FILE = "file"
    CONCEPT = "concept"
    EVENT = "event"
    TASK = "task"
    CONVERSATION = "conversation"
    BUG = "bug"


@dataclass
class Entity:
    """Base entity class."""
    entity_type: EntityType
    name: str
    entity_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type.value,
            "name": self.name,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "metadata": self.metadata,
        }


@dataclass
class Project(Entity):
    """A software project."""
    path: str = ""
    language: str = ""
    description: str = ""
    last_accessed: Optional[datetime] = None
    
    def __post_init__(self):
        if self.entity_type is None:
            self.entity_type = EntityType.PROJECT
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "path": self.path,
            "language": self.language,
            "description": self.description,
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None,
        })
        return data


@dataclass
class Person(Entity):
    """A person mentioned in your work."""
    email: str = ""
    mentions: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if self.entity_type is None:
            self.entity_type = EntityType.PERSON
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "email": self.email,
            "mentions": self.mentions,
        })
        return data


@dataclass
class File(Entity):
    """A file in a project."""
    path: str = ""
    project_id: Optional[str] = None
    content_hash: str = ""
    file_type: str = ""
    lines_of_code: int = 0
    last_modified: Optional[datetime] = None
    
    def __post_init__(self):
        if self.entity_type is None:
            self.entity_type = EntityType.FILE
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "path": self.path,
            "project_id": self.project_id,
            "content_hash": self.content_hash,
            "file_type": self.file_type,
            "lines_of_code": self.lines_of_code,
            "last_modified": self.last_modified.isoformat() if self.last_modified else None,
        })
        return data


@dataclass
class Concept(Entity):
    """A concept or topic extracted from your work."""
    occurrences: int = 0
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    
    def __post_init__(self):
        if self.entity_type is None:
            self.entity_type = EntityType.CONCEPT
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "occurrences": self.occurrences,
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        })
        return data


@dataclass
class Event(Entity):
    """An event in your digital life."""
    timestamp: datetime = field(default_factory=datetime.utcnow)
    source: str = ""  # filesystem, browser, ide, etc.
    action: str = ""  # modified, visited, committed, etc.
    target_id: Optional[str] = None  # ID of affected entity
    
    def __post_init__(self):
        if self.entity_type is None:
            self.entity_type = EntityType.EVENT
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
            "action": self.action,
            "target_id": self.target_id,
        })
        return data


@dataclass
class Task(Entity):
    """A task or todo item."""
    description: str = ""
    status: str = "open"  # open, in_progress, done, blocked
    due_date: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    project_id: Optional[str] = None
    
    def __post_init__(self):
        if self.entity_type is None:
            self.entity_type = EntityType.TASK
    
    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data.update({
            "description": self.description,
            "status": self.status,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "project_id": self.project_id,
        })
        return data


# Relation types
RELATION_TYPES = [
    "worked_on",       # Person -> Project
    "mentioned_in",    # Person -> Conversation
    "depends_on",      # Project -> Project
    "similar_to",      # Concept -> Concept
    "fixed",           # Person -> Bug
    "authored",        # Person -> File
    "references",      # File -> File
    "contains",        # Project -> File
    "related_to",      # Generic relation
    "blocked_by",      # Task -> Task
    "part_of",         # File -> Project
]
