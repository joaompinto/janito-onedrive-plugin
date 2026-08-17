"""janito-onedrive-plugin - Microsoft OneDrive tools for janito.

This plugin contributes the OneDrive tools (ListOneDriveFiles,
SearchOneDriveFiles, ReadOneDriveFile, DownloadOneDriveFile,
UploadOneDriveFile, DeleteOneDriveFile, CreateOneDriveFolder,
GetOneDriveShareLink), the OneDrive system-prompt section, and the
``/onedrive`` shell command (``/onedrive logout | status``).  It was
extracted from the core janito ``--onedrive`` / ``--onedrive-*`` flags:
instead of CLI flags the tools load when the plugin is loaded
(``--plugin ../plugins/janito-onedrive-plugin`` or installed to
``~/.janito/plugins``).

Credentials are stored with ``janito --set-secret``:

- ``azure_client_id`` - the Azure AD application (client) ID

The access/refresh tokens (``azure_access_token``, ``azure_refresh_token``,
``azure_token_expires_at``) are auto-managed by the device code flow.

``on_start()`` initiates the authentication flow automatically when the
plugin loads and the ``azure_client_id`` secret is configured, so there is
no separate authentication command to run: set the secret, restart janito,
and the device code flow runs before the plugin finishes loading.
"""

from .auth import (
    handle_onedrive_auth,
    handle_onedrive_logout,
    handle_onedrive_status,
)
from .cmd.onedrive_cmd import OnedriveCmdHandler
from .tools.create_folder import CreateOneDriveFolder
from .tools.delete_file import DeleteOneDriveFile
from .tools.download_file import DownloadOneDriveFile
from .tools.get_share_link import GetOneDriveShareLink
from .tools.list_files import ListOneDriveFiles
from .tools.read_file import ReadOneDriveFile
from .tools.search_files import SearchOneDriveFiles
from .tools.upload_file import UploadOneDriveFile

name = "onedrive"

# The only secret the user must configure; the tokens are auto-managed by
# the device code flow that ``on_start`` initiates.
REQUIRED_SECRETS = ("azure_client_id",)

SYSTEM_PROMPT = """
- You are an AI assistant with access to Microsoft OneDrive tools for file management
- Use the ListOneDriveFiles tool to browse folders and list files
- Use the SearchOneDriveFiles tool to find files by name or content
- Use the ReadOneDriveFile tool to get file metadata
- Use the DownloadOneDriveFile tool to download file content
- Use the UploadOneDriveFile tool to upload files to OneDrive
- Use the DeleteOneDriveFile tool to delete files
- Use the CreateOneDriveFolder tool to create new folders
- Use the GetOneDriveShareLink tool to create sharing links
- Explore the current directory for potential content related to the question
- When users ask about files in OneDrive, use ListOneDriveFiles first
- When users ask about searching for files, use SearchOneDriveFiles
- When users want to find specific documents, use SearchOneDriveFiles with appropriate query
"""


def on_start() -> str | None:
    """Initiate the OneDrive authentication flow when the plugin starts.

    When the ``azure_client_id`` secret is configured, the device code flow
    is initiated automatically (the same logic the old
    ``janito --onedrive-auth`` flag used), so the user does not need to run
    any separate authentication command.  When the secret is missing the
    plugin reports an error telling the user to set it and restart janito.

    Returns:
        None when the auth flow completed successfully, otherwise a string
        describing the error (surfaced by ``janito --list-plugins`` and a
        startup warning).
    """
    from janito.secrets_config import get_secret

    if not get_secret("azure_client_id"):
        return (
            "onedrive plugin: azure_client_id not configured. Set it with "
            "janito --set-secret azure_client_id=your-client-id, then restart "
            "janito."
        )

    print("onedrive plugin: starting authentication flow...")
    result = handle_onedrive_auth()
    if result == 0:
        return None
    return (
        "onedrive plugin: authentication required but not completed "
        f"(exit code {result}). Set secrets with: "
        "janito --set-secret azure_client_id=your-client-id, then restart "
        "janito."
    )


TOOLS = [
    CreateOneDriveFolder,
    DeleteOneDriveFile,
    DownloadOneDriveFile,
    GetOneDriveShareLink,
    ListOneDriveFiles,
    ReadOneDriveFile,
    SearchOneDriveFiles,
    UploadOneDriveFile,
]

CMD_HANDLERS = [OnedriveCmdHandler]

__all__ = [
    "name",
    "on_start",
    "SYSTEM_PROMPT",
    "TOOLS",
    "CMD_HANDLERS",
    "REQUIRED_SECRETS",
    "handle_onedrive_auth",
    "handle_onedrive_logout",
    "handle_onedrive_status",
    "CreateOneDriveFolder",
    "DeleteOneDriveFile",
    "DownloadOneDriveFile",
    "GetOneDriveShareLink",
    "ListOneDriveFiles",
    "ReadOneDriveFile",
    "SearchOneDriveFiles",
    "UploadOneDriveFile",
]
