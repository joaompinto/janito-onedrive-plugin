"""OneDrive tools contributed by the janito-onedrive-plugin.

This package provides tools for listing, reading, downloading, uploading,
deleting, and searching files in OneDrive using device code flow
authentication with the Microsoft Graph API.

Authentication:
    Device code flow supports both personal Microsoft accounts and
    work/school accounts.

    1. First configure your client ID:
       janito --set-secret azure_client_id=your-client-id

    2. Authenticate (automatic on startup).  When ``azure_client_id`` is
       configured, the plugin's ``on_start()`` hook runs the device code flow
       automatically; set the secret, then restart janito.

    3. Use the tools:
       janito --plugin ../plugins/janito-onedrive-plugin "List my files"

CLI Usage:
    python -m janito-onedrive-plugin.tools list-files [options]
    python -m janito-onedrive-plugin.tools read-file [options]
    python -m janito-onedrive-plugin.tools search-files [options]
    python -m janito-onedrive-plugin.tools authenticate

For AI function calling, use through the tool registry (loaded as plugin tools).

Required Secrets:
    - azure_client_id: Your Azure AD application (client) ID

Auto-managed Secrets (created during authentication):
    - azure_access_token: Current access token
    - azure_refresh_token: Refresh token for long-lived sessions
    - azure_token_expires_at: Token expiration timestamp
"""

from .create_folder import CreateOneDriveFolder
from .delete_file import DeleteOneDriveFile
from .download_file import DownloadOneDriveFile
from .get_share_link import GetOneDriveShareLink
from .list_files import ListOneDriveFiles
from .read_file import ReadOneDriveFile
from .search_files import SearchOneDriveFiles
from .upload_file import UploadOneDriveFile

__all__ = [
    "CreateOneDriveFolder",
    "DeleteOneDriveFile",
    "DownloadOneDriveFile",
    "GetOneDriveShareLink",
    "ListOneDriveFiles",
    "ReadOneDriveFile",
    "SearchOneDriveFiles",
    "UploadOneDriveFile",
]
