"""
File operation utilities
"""

import os
import shutil
import zipfile
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from .config import load_config, get_base_path

def ensure_directory(path: str) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path

    Returns:
        Path object for the directory
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path

def get_project_path(project_name: str) -> Path:
    """
    Get the path to a project's data directory.

    Args:
        project_name: Name of the project

    Returns:
        Path to project directory
    """
    return get_base_path() / "data" / "projects" / project_name

def create_project_structure(
    project_name: str,
    base_path: Optional[str] = None,
    project_type: str = "workflow"
) -> Path:
    """
    Create standardized project folder structure.

    Args:
        project_name: Name of the project
        base_path: Base path for project (uses default if not specified)
        project_type: Type of project for custom structure

    Returns:
        Path to created project directory
    """
    config = load_config()

    if base_path:
        project_root = Path(base_path) / project_name
    else:
        project_root = get_project_path(project_name)

    # Create main project folders
    folders = config.get('file_structure', {}).get('project_folders', [
        "01_Discovery",
        "02_Planning",
        "03_Development",
        "04_Testing",
        "05_Deployment",
        "06_Documentation",
        "07_Client_Communications",
        "08_Deliverables"
    ])

    for folder in folders:
        (project_root / folder).mkdir(parents=True, exist_ok=True)

    # Create development subfolders
    dev_subfolders = config.get('file_structure', {}).get('development_subfolders', [
        "scripts",
        "configs",
        "data",
        "logs",
        "backups"
    ])

    dev_path = project_root / "03_Development"
    for subfolder in dev_subfolders:
        (dev_path / subfolder).mkdir(parents=True, exist_ok=True)

    # Create .gitkeep files to preserve empty directories
    for folder in project_root.rglob("*"):
        if folder.is_dir() and not any(folder.iterdir()):
            (folder / ".gitkeep").touch()

    return project_root

def copy_template_files(
    source_dir: str,
    dest_dir: str,
    context: dict = None
) -> List[Path]:
    """
    Copy template files to destination, optionally rendering them.

    Args:
        source_dir: Source directory with templates
        dest_dir: Destination directory
        context: Optional context for template rendering

    Returns:
        List of created file paths
    """
    from .templates import render_string_template

    source = Path(source_dir)
    dest = Path(dest_dir)
    created_files = []

    if not source.exists():
        raise FileNotFoundError(f"Source directory not found: {source}")

    dest.mkdir(parents=True, exist_ok=True)

    for file in source.rglob("*"):
        if file.is_file():
            relative_path = file.relative_to(source)
            dest_file = dest / relative_path
            dest_file.parent.mkdir(parents=True, exist_ok=True)

            # Render template files
            if context and file.suffix in ['.md', '.txt', '.html', '.yaml', '.json']:
                with open(file, 'r') as f:
                    content = f.read()

                try:
                    rendered = render_string_template(content, context)
                    with open(dest_file, 'w') as f:
                        f.write(rendered)
                except Exception:
                    # If rendering fails, copy as-is
                    shutil.copy2(file, dest_file)
            else:
                shutil.copy2(file, dest_file)

            created_files.append(dest_file)

    return created_files

def create_zip_package(
    source_dir: str,
    output_path: str,
    exclude_patterns: List[str] = None
) -> Path:
    """
    Create a ZIP package from a directory.

    Args:
        source_dir: Directory to package
        output_path: Output ZIP file path
        exclude_patterns: Patterns to exclude (e.g., ['*.pyc', '__pycache__'])

    Returns:
        Path to created ZIP file
    """
    import fnmatch

    source = Path(source_dir)
    output = Path(output_path)

    if exclude_patterns is None:
        exclude_patterns = [
            '*.pyc',
            '__pycache__',
            '.git',
            '.gitkeep',
            '*.log',
            '.DS_Store',
            'Thumbs.db'
        ]

    output.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file in source.rglob("*"):
            if file.is_file():
                # Check exclusions
                relative_path = str(file.relative_to(source))
                excluded = False

                for pattern in exclude_patterns:
                    if fnmatch.fnmatch(file.name, pattern) or \
                       fnmatch.fnmatch(relative_path, pattern):
                        excluded = True
                        break

                if not excluded:
                    zipf.write(file, relative_path)

    return output

def get_file_info(file_path: str) -> dict:
    """
    Get information about a file.

    Args:
        file_path: Path to file

    Returns:
        Dictionary with file information
    """
    path = Path(file_path)

    if not path.exists():
        return None

    stat = path.stat()

    return {
        'name': path.name,
        'path': str(path),
        'size': stat.st_size,
        'size_human': _human_readable_size(stat.st_size),
        'created': datetime.fromtimestamp(stat.st_ctime),
        'modified': datetime.fromtimestamp(stat.st_mtime),
        'extension': path.suffix,
        'is_file': path.is_file(),
        'is_dir': path.is_dir()
    }

def _human_readable_size(size: int) -> str:
    """Convert bytes to human readable format."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"

def list_project_files(
    project_name: str,
    pattern: str = "*"
) -> List[dict]:
    """
    List files in a project directory.

    Args:
        project_name: Name of the project
        pattern: Glob pattern for filtering

    Returns:
        List of file info dictionaries
    """
    project_path = get_project_path(project_name)

    if not project_path.exists():
        return []

    files = []
    for file in project_path.rglob(pattern):
        if file.is_file():
            files.append(get_file_info(str(file)))

    return sorted(files, key=lambda x: x['path'])

def backup_file(file_path: str) -> Path:
    """
    Create a backup of a file.

    Args:
        file_path: Path to file to backup

    Returns:
        Path to backup file
    """
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{path.stem}_{timestamp}{path.suffix}"
    backup_path = path.parent / "backups" / backup_name

    backup_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, backup_path)

    return backup_path
