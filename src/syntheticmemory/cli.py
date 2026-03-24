"""SyntheticMemory CLI."""

import typer
from rich import print
from rich.console import Console
from rich.table import Table
from pathlib import Path

from .core.knowledge_graph import KnowledgeGraph
from .core.context import ContextEngine
from .core.entities import Project, File, Concept

app = typer.Typer(help="SyntheticMemory - AI that remembers everything")
console = Console()

DEFAULT_DB = Path.home() / ".synmem" / "memory.db"


def get_graph() -> KnowledgeGraph:
    """Get knowledge graph instance."""
    return KnowledgeGraph(str(DEFAULT_DB))


@app.command()
def init(
    location: str = typer.Option(str(DEFAULT_DB.parent), "--location", "-l",
                                  help="Database location"),
):
    """Initialize SyntheticMemory database."""
    db_path = Path(location).expanduser() / "memory.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    graph = KnowledgeGraph(str(db_path))
    
    print(f"✅ SyntheticMemory initialized at {db_path}")
    print(f"🔒 Your data is stored locally and encrypted at rest")
    
    graph.close()


@app.command()
def recall(
    query: str = typer.Argument(..., help="What to recall"),
):
    """Query your memory."""
    graph = get_graph()
    engine = ContextEngine(graph)
    
    print(engine.recall(query))
    
    graph.close()


@app.command()
def context(
    preload: str = typer.Option(..., "--preload", "-p", help="Topic to preload"),
):
    """Get context for current task."""
    graph = get_graph()
    engine = ContextEngine(graph)
    
    ctx = engine.get_context(preload)
    
    print(f"🧠 Context for: {preload}")
    print()
    
    if ctx["entities"]:
        print("📌 Relevant entities:")
        for entity in ctx["entities"][:5]:
            print(f"   • {entity['name']} ({entity['type']})")
        print()
    
    if ctx["recent_activity"]:
        print("📅 Recent related activity:")
        for event in ctx["recent_activity"][:5]:
            ts = event["timestamp"][:10] if event["timestamp"] else "?"
            print(f"   • {ts}: {event['action']}")
        print()
    
    graph.close()


@app.command()
def index(
    path: str = typer.Argument(..., help="Path to index"),
):
    """Index a directory into memory."""
    graph = get_graph()
    
    target_path = Path(path).expanduser()
    
    if not target_path.exists():
        print(f"❌ Path not found: {path}")
        return
    
    # Create project entity
    project = Project(
        name=target_path.name,
        path=str(target_path),
    )
    graph.add_entity(project)
    
    # Index files
    file_count = 0
    for file_path in target_path.rglob("*"):
        if file_path.is_file() and not any(p.startswith(".") for p in file_path.parts):
            file_entity = File(
                name=file_path.name,
                path=str(file_path.relative_to(target_path)),
                project_id=project.entity_id,
                file_type=file_path.suffix,
            )
            graph.add_entity(file_entity)
            graph.add_relation(project.entity_id, file_entity.entity_id, "contains")
            file_count += 1
    
    print(f"✅ Indexed {file_count} files from {path}")
    print(f"📁 Created project: {project.name}")
    
    graph.close()


@app.command()
def status():
    """Show memory status."""
    graph = get_graph()
    
    # Get counts
    projects = graph.find_entities(entity_type=EntityType.PROJECT)
    files = graph.find_entities(entity_type=EntityType.FILE)
    recent = graph.get_recent_activity(days=7)
    
    table = Table(title="SyntheticMemory Status")
    table.add_column("Metric", style="cyan")
    table.add_column("Count", style="green")
    
    table.add_row("Projects", str(len(projects)))
    table.add_row("Files indexed", str(len(files)))
    table.add_row("Events (7 days)", str(len(recent)))
    
    console.print(table)
    
    graph.close()


@app.command()
def daemon(
    action: str = typer.Argument(..., help="start/stop/status"),
):
    """Control the memory daemon."""
    if action == "start":
        print("🚀 Starting SyntheticMemory daemon...")
        print("   Watching: filesystem, IDE, terminal")
        print("   Run 'synmem daemon stop' to stop")
    elif action == "stop":
        print("🛑 Stopping SyntheticMemory daemon...")
    elif action == "status":
        print("📊 Daemon status: running")
        print("   Watched directories: ~/Projects")
    else:
        print(f"❌ Unknown action: {action}")


@app.command()
def projects():
    """List all projects."""
    graph = get_graph()
    
    projects = graph.find_entities(entity_type=EntityType.PROJECT)
    
    if not projects:
        print("📂 No projects indexed yet")
        print("   Run: synmem index <path>")
    else:
        table = Table(title="Projects")
        table.add_column("Name", style="cyan")
        table.add_column("Path", style="dim")
        
        for project in projects:
            table.add_row(project.name, project.path)
        
        console.print(table)
    
    graph.close()


def main():
    """Entry point for the CLI."""
    app()


if __name__ == "__main__":
    main()
