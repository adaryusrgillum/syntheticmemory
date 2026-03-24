"""Context surfacing engine for SyntheticMemory."""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from .knowledge_graph import KnowledgeGraph
from .entities import Entity, EntityType


class ContextEngine:
    """Surfaces relevant context based on current task."""
    
    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph
    
    def get_context(self, query: str, limit: int = 10) -> Dict[str, Any]:
        """Get contextual information for a query."""
        # Search for relevant entities
        search_results = self.graph.search(query, limit=limit)
        
        # Get related information
        context = {
            "query": query,
            "timestamp": datetime.utcnow().isoformat(),
            "entities": [],
            "recent_activity": [],
            "related_projects": [],
            "suggested_context": [],
        }
        
        for entity, score in search_results:
            entity_data = {
                "id": entity.entity_id,
                "type": entity.entity_type.value,
                "name": entity.name,
                "relevance": score,
            }
            
            # Get relations for this entity
            relations = self.graph.get_relations(entity.entity_id)
            entity_data["relations"] = relations
            
            context["entities"].append(entity_data)
            
            # Track projects
            if entity.entity_type == EntityType.PROJECT:
                context["related_projects"].append(entity.name)
        
        # Get recent activity
        context["recent_activity"] = self.graph.get_recent_activity(days=7)
        
        # Generate suggestions
        context["suggested_context"] = self._generate_suggestions(query, context["entities"])
        
        return context
    
    def recall(self, query: str, time_range: Optional[tuple] = None) -> str:
        """Natural language recall query."""
        context = self.get_context(query)
        
        # Format response
        lines = [f"🔍 Results for: '{query}'", ""]
        
        if context["entities"]:
            lines.append("📌 Related:")
            for entity_data in context["entities"][:5]:
                lines.append(f"   • {entity_data['name']} ({entity_data['type']})")
            lines.append("")
        
        if context["recent_activity"]:
            lines.append("📅 Recent activity:")
            for event in context["recent_activity"][:5]:
                ts = event["timestamp"][:10] if event["timestamp"] else "Unknown"
                lines.append(f"   • {ts}: {event['action']} - {event.get('entity_name', 'Unknown')}")
            lines.append("")
        
        if context["suggested_context"]:
            lines.append("💡 You might also want to know:")
            for suggestion in context["suggested_context"][:3]:
                lines.append(f"   • {suggestion}")
        
        return "\n".join(lines)
    
    def get_project_status(self, project_name: str) -> Dict[str, Any]:
        """Get comprehensive status of a project."""
        # Find the project
        projects = self.graph.find_entities(
            entity_type=EntityType.PROJECT,
            name_pattern=project_name
        )
        
        if not projects:
            return {"error": f"Project '{project_name}' not found"}
        
        project = projects[0]
        
        # Get related entities
        relations = self.graph.get_relations(project.entity_id)
        
        # Get timeline for this project
        timeline = self.graph.get_timeline(limit=50)
        project_events = [
            e for e in timeline 
            if e.get("entity_id") == project.entity_id
        ]
        
        return {
            "project": project.to_dict(),
            "relations": relations,
            "recent_events": project_events[:10],
            "last_active": project_events[0]["timestamp"] if project_events else None,
        }
    
    def _generate_suggestions(self, query: str, entities: List[Dict]) -> List[str]:
        """Generate contextual suggestions."""
        suggestions = []
        
        # Time-based suggestions
        if "yesterday" in query.lower() or "last" in query.lower():
            suggestions.append("You can also ask about specific dates like 'January 15'")
        
        # Topic-based suggestions
        topic_hints = {
            "bug": "Try: 'Show me recent bugs I've fixed'",
            "auth": "Related: OAuth2, JWT, login systems",
            "database": "Related: migrations, queries, schema changes",
            "meeting": "Try: 'Who did I meet with last week?'",
        }
        
        for keyword, suggestion in topic_hints.items():
            if keyword in query.lower():
                suggestions.append(suggestion)
        
        return suggestions
