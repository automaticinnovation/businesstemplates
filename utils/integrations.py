"""
Third-party integration utilities
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .config import load_config, get_base_path

class GoogleDriveClient:
    """Client for Google Drive operations."""

    def __init__(self):
        self.config = load_config()
        self.drive_config = self.config.get('integrations', {}).get('google_drive', {})
        self._service = None

    def _get_service(self):
        """Get or create Google Drive service."""
        if self._service is not None:
            return self._service

        try:
            from google.oauth2.credentials import Credentials
            from google_auth_oauthlib.flow import InstalledAppFlow
            from google.auth.transport.requests import Request
            from googleapiclient.discovery import build

            SCOPES = ['https://www.googleapis.com/auth/drive.file']

            creds = None
            token_path = get_base_path() / "config" / "google_token.json"
            creds_path = get_base_path() / "config" / "google_credentials.json"

            if token_path.exists():
                creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not creds_path.exists():
                        raise FileNotFoundError(
                            "Google credentials not found. "
                            "Please add google_credentials.json to config/"
                        )
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(creds_path), SCOPES
                    )
                    creds = flow.run_local_server(port=0)

                with open(token_path, 'w') as token:
                    token.write(creds.to_json())

            self._service = build('drive', 'v3', credentials=creds)
            return self._service

        except ImportError:
            raise ImportError(
                "Google API libraries not installed. "
                "Run: pip install google-api-python-client google-auth-httplib2 google-auth-oauthlib"
            )

    def create_folder(
        self,
        name: str,
        parent_id: str = None
    ) -> str:
        """
        Create a folder in Google Drive.

        Args:
            name: Folder name
            parent_id: Parent folder ID (uses root if not specified)

        Returns:
            Created folder ID
        """
        service = self._get_service()

        file_metadata = {
            'name': name,
            'mimeType': 'application/vnd.google-apps.folder'
        }

        if parent_id:
            file_metadata['parents'] = [parent_id]
        elif self.drive_config.get('root_folder_id'):
            file_metadata['parents'] = [self.drive_config['root_folder_id']]

        folder = service.files().create(
            body=file_metadata,
            fields='id'
        ).execute()

        return folder.get('id')

    def create_project_folder(
        self,
        project_name: str,
        include_subfolders: bool = True
    ) -> Dict[str, str]:
        """
        Create a complete project folder structure.

        Args:
            project_name: Name of the project
            include_subfolders: Whether to create standard subfolders

        Returns:
            Dictionary mapping folder names to IDs
        """
        folders = {}

        # Create main project folder
        main_id = self.create_folder(project_name)
        folders['root'] = main_id

        if include_subfolders:
            # Get standard folders from config
            config = load_config()
            subfolder_names = config.get('file_structure', {}).get('project_folders', [
                "01_Discovery",
                "02_Planning",
                "03_Development",
                "04_Testing",
                "05_Deployment",
                "06_Documentation"
            ])

            for folder_name in subfolder_names:
                folder_id = self.create_folder(folder_name, main_id)
                folders[folder_name] = folder_id

        return folders

    def share_folder(
        self,
        folder_id: str,
        email: str,
        role: str = 'reader'
    ) -> bool:
        """
        Share a folder with a user.

        Args:
            folder_id: Folder ID to share
            email: Email address to share with
            role: Permission role (reader, writer, commenter)

        Returns:
            True if successful
        """
        service = self._get_service()

        permission = {
            'type': 'user',
            'role': role,
            'emailAddress': email
        }

        service.permissions().create(
            fileId=folder_id,
            body=permission,
            sendNotificationEmail=True
        ).execute()

        return True

    def upload_file(
        self,
        file_path: str,
        folder_id: str = None,
        name: str = None
    ) -> str:
        """
        Upload a file to Google Drive.

        Args:
            file_path: Local file path
            folder_id: Destination folder ID
            name: Optional custom name

        Returns:
            Uploaded file ID
        """
        from googleapiclient.http import MediaFileUpload

        service = self._get_service()
        path = Path(file_path)

        file_metadata = {
            'name': name or path.name
        }

        if folder_id:
            file_metadata['parents'] = [folder_id]

        media = MediaFileUpload(
            str(path),
            resumable=True
        )

        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id'
        ).execute()

        return file.get('id')


class ProjectManagementClient:
    """Client for project management tool operations."""

    def __init__(self):
        self.config = load_config()
        self.pm_config = self.config.get('integrations', {}).get('project_management', {})
        self.tool = self.pm_config.get('tool', 'none')
        self._client = None

    def _get_client(self):
        """Get or create PM tool client."""
        if self._client is not None:
            return self._client

        api_key = os.getenv(self.pm_config.get('api_key_env', 'PM_API_KEY'), '')

        if not api_key:
            raise ValueError(
                f"API key not found. Set {self.pm_config.get('api_key_env', 'PM_API_KEY')} environment variable."
            )

        if self.tool == 'asana':
            try:
                import asana
                self._client = asana.Client.access_token(api_key)
                return self._client
            except ImportError:
                raise ImportError("Asana library not installed. Run: pip install asana")

        elif self.tool == 'trello':
            # Trello uses API key + token
            api_secret = os.getenv('TRELLO_TOKEN', '')
            if not api_secret:
                raise ValueError("Trello token not found. Set TRELLO_TOKEN environment variable.")

            return {'api_key': api_key, 'token': api_secret}

        else:
            raise ValueError(f"Unsupported project management tool: {self.tool}")

    def create_project(
        self,
        name: str,
        project_type: str = 'workflow'
    ) -> str:
        """
        Create a new project/board.

        Args:
            name: Project name
            project_type: Type of project for template

        Returns:
            Project/board ID
        """
        if self.tool == 'asana':
            client = self._get_client()
            workspace_id = self.pm_config.get('workspace_id')

            if not workspace_id:
                raise ValueError("Asana workspace_id not configured")

            project = client.projects.create_in_workspace(
                workspace_id,
                {'name': name}
            )
            return project['gid']

        elif self.tool == 'trello':
            import requests
            creds = self._get_client()

            response = requests.post(
                'https://api.trello.com/1/boards',
                params={
                    'name': name,
                    'key': creds['api_key'],
                    'token': creds['token']
                }
            )
            response.raise_for_status()
            return response.json()['id']

        return ""

    def create_task(
        self,
        project_id: str,
        name: str,
        description: str = "",
        due_date: datetime = None,
        assignee: str = None
    ) -> str:
        """
        Create a task in a project.

        Args:
            project_id: Project/board ID
            name: Task name
            description: Task description
            due_date: Due date
            assignee: Assignee ID

        Returns:
            Task ID
        """
        if self.tool == 'asana':
            client = self._get_client()

            task_data = {
                'name': name,
                'projects': [project_id]
            }

            if description:
                task_data['notes'] = description

            if due_date:
                task_data['due_on'] = due_date.strftime('%Y-%m-%d')

            if assignee:
                task_data['assignee'] = assignee

            task = client.tasks.create_in_workspace(
                self.pm_config.get('workspace_id'),
                task_data
            )
            return task['gid']

        elif self.tool == 'trello':
            import requests
            creds = self._get_client()

            # For Trello, we need a list ID
            # First, get lists for the board
            lists_response = requests.get(
                f'https://api.trello.com/1/boards/{project_id}/lists',
                params={
                    'key': creds['api_key'],
                    'token': creds['token']
                }
            )
            lists_response.raise_for_status()
            lists = lists_response.json()

            if not lists:
                raise ValueError("No lists found in Trello board")

            # Create card in first list
            response = requests.post(
                'https://api.trello.com/1/cards',
                params={
                    'name': name,
                    'desc': description,
                    'idList': lists[0]['id'],
                    'key': creds['api_key'],
                    'token': creds['token']
                }
            )
            response.raise_for_status()
            return response.json()['id']

        return ""

    def create_project_from_template(
        self,
        name: str,
        project_type: str = 'workflow'
    ) -> str:
        """
        Create a project with standard phases/lists and tasks.

        Args:
            name: Project name
            project_type: Type of project

        Returns:
            Project ID
        """
        config = load_config()
        project_types = config.get('project_types', {})
        type_config = project_types.get(project_type, {})

        # Create the project
        project_id = self.create_project(name, project_type)

        # Create phases as sections/lists
        phases = type_config.get('default_phases', [])

        if self.tool == 'asana':
            client = self._get_client()
            for i, phase in enumerate(phases):
                client.sections.create_in_project(
                    project_id,
                    {'name': phase}
                )

        elif self.tool == 'trello':
            import requests
            creds = self._get_client()

            # Delete default lists first
            lists_response = requests.get(
                f'https://api.trello.com/1/boards/{project_id}/lists',
                params={
                    'key': creds['api_key'],
                    'token': creds['token']
                }
            )
            for lst in lists_response.json():
                requests.put(
                    f"https://api.trello.com/1/lists/{lst['id']}/closed",
                    params={
                        'value': 'true',
                        'key': creds['api_key'],
                        'token': creds['token']
                    }
                )

            # Create new lists for phases
            for phase in phases:
                requests.post(
                    'https://api.trello.com/1/lists',
                    params={
                        'name': phase,
                        'idBoard': project_id,
                        'key': creds['api_key'],
                        'token': creds['token']
                    }
                )

        return project_id


def get_integration_client(integration_name: str) -> Any:
    """
    Get a client for the specified integration.

    Args:
        integration_name: Name of integration (google_drive, project_management)

    Returns:
        Integration client instance
    """
    if integration_name == 'google_drive':
        return GoogleDriveClient()
    elif integration_name == 'project_management':
        return ProjectManagementClient()
    else:
        raise ValueError(f"Unknown integration: {integration_name}")
