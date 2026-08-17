# janito-onedrive-plugin

Microsoft OneDrive tools for [janito](https://github.com/joaompinto/janito), as a
plugin.  This is the extraction of the old built-in `--onedrive` / `--onedrive-*`
flags into the plugin system: instead of CLI flags, the tools, the
OneDrive-specific system prompt, and the `/onedrive` shell commands load when
the plugin is loaded.

## Tools

| Tool | Permissions | Description |
|------|-------------|-------------|
| `ListOneDriveFiles` | `r` | List files and folders |
| `SearchOneDriveFiles` | `r` | Search for files by name/content |
| `ReadOneDriveFile` | `r` | Get file metadata (and text content) |
| `DownloadOneDriveFile` | `r` | Download file content |
| `UploadOneDriveFile` | `w` | Upload files |
| `DeleteOneDriveFile` | `rw` | Delete files/folders |
| `CreateOneDriveFolder` | `w` | Create folders |
| `GetOneDriveShareLink` | `r` | Create share links |

## Setup

### 1. Register an Azure AD Application

1. Go to [Azure Portal](https://portal.azure.com) → **Azure Active Directory** → **App registrations**
2. Click **"New registration"**
3. Set a name (e.g., "janito OneDrive")
4. Choose supported account types:
   - **For personal Microsoft accounts only**: Select "Accounts in any personal Microsoft account (e.g. hotmail.com, outlook.com, live.com)"
     - **Important**: This uses the `/consumers` endpoint
   - **For work/school accounts only**: Select "Accounts in any organizational directory"
     - **Important**: This uses the `/organizations` endpoint
   - **For both**: Select both options and contact support
5. Click **"Register"**
6. Copy the **"Application (client) ID"**

### 2. Configure the Client ID Secret

```bash
# Set your client ID
janito --set-secret azure_client_id=your-client-id
```

Then **restart janito**.  The access and refresh tokens (`azure_access_token`,
`azure_refresh_token`, `azure_token_expires_at`) are stored automatically by
the device code flow.

### 3. Authenticate (Automatic on Startup)

Authentication is **automatic**: when the plugin loads, its `on_start()` hook
checks that the `azure_client_id` secret is configured and **runs the
authentication flow** (the device code flow the old `janito --onedrive-auth`
flag used).  Just start janito:

```text
onedrive plugin: starting authentication flow...

  Step 1: Open this URL in your browser:
     https://microsoft.com/devicelogin

  Step 2: Enter this code:
     ABC123XYZ

  Step 3: Sign in with your Microsoft account
  Step 4: Click 'Continue' to grant permissions

  Waiting for authentication...
  ✓ Authentication successful!
```

If the secret is missing, the plugin tells you to set it and restart janito:

```text
onedrive plugin: azure_client_id not configured. Set it with
janito --set-secret azure_client_id=your-client-id, then restart janito.
```

### Shell Commands

| Command | Description |
|---------|-------------|
| `/onedrive status` | Check current authentication status |
| `/onedrive logout` | Sign out and clear stored credentials |

### Checking Authentication Status

```text
/onedrive status
```

This command displays:

- **Authenticated**: Shows the client ID and token validity/expiration.
- **Not authenticated**: Prompts you to restart janito to run the
  authentication flow.

Example output when authenticated:

```text
OneDrive Authentication Status
  Client ID:      abcd1234...wxyz9876
  Access Token:   ✓ Valid (expires in 3234s)
  Refresh Token:  ✓ Stored
✓ Authenticated and ready to use!
```

### Logging Out

```text
/onedrive logout
```

This command:

- Clears the stored access and refresh tokens
- Does **not** revoke app permissions (manage in Microsoft account settings)

After logging out you'll need to re-authenticate to use the OneDrive tools
again — just restart janito and the plugin runs the authentication flow.

## Installing the Plugin

```bash
# Load directly from a checkout
janito --plugin ../plugins/janito-onedrive-plugin

# Or install it so it autoloads on every run:
janito --install-plugin https://github.com/joaompinto/janito-onedrive-plugin
```

## Usage

### Interactive Chat Mode

```bash
# Start interactive chat with OneDrive tools enabled
janito --plugin ../plugins/janito-onedrive-plugin
```

Example conversation:

```text
You: List my files in Documents
AI: Let me check your OneDrive...
[Uses ListOneDriveFiles tool]
Here are the items in Documents:
  📁 Projects
  📄 report.pdf (1.2 MB)
  ...
```

### Single Prompt Mode

```bash
# List files
janito --plugin ../plugins/janito-onedrive-plugin "List my files in Documents"

# Search for files
janito --plugin ../plugins/janito-onedrive-plugin "Find all PDF files in my OneDrive"

# Download a file
janito --plugin ../plugins/janito-onedrive-plugin "Download the quarterly report from the Finance folder"

# Upload a file
janito --plugin ../plugins/janito-onedrive-plugin "Upload notes.txt to Documents"

# Create a share link
janito --plugin ../plugins/janito-onedrive-plugin "Create a share link for report.pdf"
```

### List Available OneDrive Tools

```bash
janito --plugin ../plugins/janito-onedrive-plugin --list-tools
```

## CLI Access

The tools also ship a standalone CLI (the old
`python -m janito.tools.onedrive` interface, now part of the plugin):

```bash
# From the repo root (the plugin's parent must be on sys.path)
python -m janito-onedrive-plugin.tools list-files
python -m janito-onedrive-plugin.tools list-files --path Documents --folders-only
python -m janito-onedrive-plugin.tools search-files "report"
python -m janito-onedrive-plugin.tools search-files "report" --type docx --folder Projects
python -m janito-onedrive-plugin.tools read-file "Documents/readme.txt"
python -m janito-onedrive-plugin.tools read-file "Documents/readme.txt" --content
python -m janito-onedrive-plugin.tools authenticate
python -m janito-onedrive-plugin.tools status
python -m janito-onedrive-plugin.tools logout
```

## Common Use Cases

### Browse OneDrive Files

```python
ListOneDriveFiles(path="", limit=50)          # list root folder
ListOneDriveFiles(path="Documents/Projects", limit=100)
```

### Search for Documents

```python
SearchOneDriveFiles(query="quarterly report", file_type_filter="pdf")
SearchOneDriveFiles(query="presentation", folder_path="Documents")
```

### Download a File

```python
DownloadOneDriveFile(path="Documents/report.pdf", output_path="/tmp/local_report.pdf")
```

### Upload a File

```python
UploadOneDriveFile(path="Documents/uploaded_notes.txt", content="These are my notes...")
UploadOneDriveFile(path="Documents/backup.zip", local_path="/tmp/backup.zip")
```

### Create a Share Link

```python
GetOneDriveShareLink(path="Documents/report.pdf", link_type="view", scope="anonymous")
```

## Troubleshooting

### "azure_client_id not configured"

Run: `janito --set-secret azure_client_id=your-client-id`, then **restart
janito**.  See the Setup section above.

### "Not authenticated"

Restart janito to run the authentication flow.

### "Authentication expired"

Restart janito to re-authenticate.

### "Refresh token expired"

Restart janito to re-authenticate.  The refresh token can expire if the
app has been idle for a long time or the app registration's token
configuration was changed.

### Token Expiration

Access tokens typically expire after 1 hour.  The tools automatically refresh
tokens using the stored refresh token, so you shouldn't need to re-authenticate
frequently.

### File Size Limits

- Simple upload: Up to 4MB
- Resumable upload: Supports large files (automatically used for files >4MB)

## Security Notes

- Secrets are stored in `~/.janito/secrets.json` with restricted permissions (600)
- Treat your `azure_client_id` and tokens like credentials; don't share them
- Revoke app access via your Microsoft account security settings if needed

## Development

```bash
# Run the plugin-local tests (from the plugin directory)
python -m pytest tests/
```

## Graph API Reference

For more details on the Microsoft Graph API:

- [DriveItem documentation](https://docs.microsoft.com/en-us/graph/api/resources/driveitem)
- [Graph API overview](https://docs.microsoft.com/en-us/graph/api/overview)
