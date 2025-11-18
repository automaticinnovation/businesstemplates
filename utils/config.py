"""
Configuration management utilities
"""

import os
import yaml
from pathlib import Path
from typing import Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Cache for loaded config
_config_cache = {}

def get_base_path() -> Path:
    """Get the base path of the business templates project."""
    return Path(__file__).parent.parent

def load_config(config_name: str = "business_config") -> dict:
    """
    Load a YAML configuration file.

    Args:
        config_name: Name of config file (without .yaml extension)

    Returns:
        Dictionary with configuration values
    """
    global _config_cache

    if config_name in _config_cache:
        return _config_cache[config_name]

    config_path = get_base_path() / "config" / f"{config_name}.yaml"

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    # Replace environment variable placeholders
    config = _resolve_env_vars(config)

    _config_cache[config_name] = config
    return config

def _resolve_env_vars(obj: Any) -> Any:
    """Recursively resolve environment variable references in config."""
    if isinstance(obj, dict):
        return {k: _resolve_env_vars(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [_resolve_env_vars(item) for item in obj]
    elif isinstance(obj, str):
        # Handle ${ENV_VAR} syntax
        if obj.startswith("${") and obj.endswith("}"):
            env_var = obj[2:-1]
            return os.getenv(env_var, "")
        # Handle _env suffix for API keys
        if obj.endswith("_env"):
            return os.getenv(obj[:-4], "")
        return obj
    return obj

def get_config_value(key_path: str, default: Any = None) -> Any:
    """
    Get a specific value from the config using dot notation.

    Args:
        key_path: Dot-separated path to config value (e.g., "business.name")
        default: Default value if key not found

    Returns:
        Configuration value or default
    """
    config = load_config()
    keys = key_path.split(".")

    value = config
    for key in keys:
        if isinstance(value, dict) and key in value:
            value = value[key]
        else:
            return default

    return value

def save_config(config: dict, config_name: str = "business_config") -> None:
    """
    Save configuration to YAML file.

    Args:
        config: Configuration dictionary to save
        config_name: Name of config file (without .yaml extension)
    """
    global _config_cache

    config_path = get_base_path() / "config" / f"{config_name}.yaml"

    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    # Update cache
    _config_cache[config_name] = config

def clear_config_cache() -> None:
    """Clear the configuration cache."""
    global _config_cache
    _config_cache = {}

def get_project_config(project_name: str) -> Optional[dict]:
    """
    Load project-specific configuration.

    Args:
        project_name: Name of the project

    Returns:
        Project configuration or None if not found
    """
    project_config_path = get_base_path() / "data" / "projects" / project_name / "project_config.yaml"

    if not project_config_path.exists():
        return None

    with open(project_config_path, 'r') as f:
        return yaml.safe_load(f)

def save_project_config(project_name: str, config: dict) -> None:
    """
    Save project-specific configuration.

    Args:
        project_name: Name of the project
        config: Configuration dictionary to save
    """
    project_path = get_base_path() / "data" / "projects" / project_name
    project_path.mkdir(parents=True, exist_ok=True)

    config_path = project_path / "project_config.yaml"

    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
