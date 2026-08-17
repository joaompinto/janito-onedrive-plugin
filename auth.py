"""
OneDrive authentication logic for the janito-onedrive-plugin.

These functions back the plugin's ``on_start()`` hook (which initiates the
device code auth flow automatically when the plugin loads and the
``azure_client_id`` secret is configured) and the ``/onedrive`` shell
commands (``/onedrive logout``, ``/onedrive status``).  They were extracted
from the old built-in ``janito --onedrive-*`` CLI flags into the plugin.
"""

import sys
import time

from janito.secrets_config import get_secret


def handle_onedrive_auth() -> int:
    """Run the OneDrive device code authentication flow.

    Returns:
        int: 0 on success, 1 on failure, 130 when cancelled.
    """
    from .tools.device_code_auth import DeviceCodeAuth, store_token_data

    client_id = get_secret("azure_client_id")

    if not client_id:
        print("Error: azure_client_id not configured.", file=sys.stderr)
        print("\nPlease set your Azure client ID first:", file=sys.stderr)
        print("  janito --set-secret azure_client_id=your-client-id", file=sys.stderr)
        print("\nThen restart janito.", file=sys.stderr)
        print("\nTo get a client ID:", file=sys.stderr)
        print(
            "1. Go to https://portal.azure.com \u2192 Azure Active Directory \u2192 App registrations",
            file=sys.stderr,
        )
        print("2. Click 'New registration'", file=sys.stderr)
        print("3. Enter name: 'janito OneDrive'", file=sys.stderr)
        print(
            "4. For personal accounts: Select 'Accounts in any personal Microsoft account'",
            file=sys.stderr,
        )
        print("5. Click 'Register'", file=sys.stderr)
        print("6. Copy the 'Application (client) ID'", file=sys.stderr)
        return 1

    print()

    try:
        # Get device code
        auth = DeviceCodeAuth(client_id)
        user_code, verification_url = auth.get_device_code()

        from rich.console import Console
        from rich.panel import Panel

        Console(markup=False).print(
            Panel(
                "[bold]MICROSOFT ONEDRIVE AUTHENTICATION[/bold]\n\n"
                "  Step 1: Open this URL in your browser:\n"
                f"     {verification_url}\n"
                "\n"
                "  Step 2: Enter this code:\n"
                f"     {user_code}\n"
                "\n"
                "  Step 3: Sign in with your Microsoft account\n"
                "  Step 4: Click 'Continue' to grant permissions\n"
                "\n"
                "  Waiting for authentication...",
                border_style="cyan",
            )
        )

        # Poll for token
        token_data = auth.poll_for_token()

        # Store tokens
        store_token_data(token_data)

        print("\n  [OK] Authentication successful!")
        print("\nYour tokens have been saved and will be automatically refreshed.")
        print("\nYou can now use the OneDrive tools:")
        print("  janito --plugin ../plugins/janito-onedrive-plugin \"List my files\"")

        return 0

    except KeyboardInterrupt:
        print("\n\nAuthentication cancelled.")
        return 130
    except Exception as e:
        print(f"\n\n[ERROR] Authentication failed: {e}", file=sys.stderr)
        return 1


def handle_onedrive_logout() -> int:
    """Clear the stored OneDrive authentication tokens."""
    from .tools.device_code_auth import clear_tokens

    print("Clearing OneDrive authentication tokens...")
    clear_tokens()
    print("[OK] Logged out successfully.")
    print("\nTo log in again, restart janito (the plugin will re-authenticate).")
    return 0


def handle_onedrive_status() -> int:
    """Show the current OneDrive authentication status."""
    from rich.console import Console
    from rich.table import Table

    client_id = get_secret("azure_client_id")
    access_token = get_secret("azure_access_token")
    refresh_token = get_secret("azure_refresh_token")

    console = Console(markup=False)

    if not client_id:
        print("OneDrive Authentication Status")
        print("Client ID: Not configured")
        print("\nSet your client ID with:")
        print("  janito --set-secret azure_client_id=your-client-id")
        print("\nThen restart janito.")
        return 1

    table = Table(
        title="OneDrive Authentication Status",
        title_style="bold",
        header_style="bold cyan",
        show_header=False,
        box=None,
        pad_edge=False,
    )
    table.add_column("Key", style="green", no_wrap=True)
    table.add_column("Value", overflow="fold")
    table.add_row("Client ID", f"{client_id[:8]}...{client_id[-8:]}")

    if access_token and refresh_token:
        expires_at_str = get_secret("azure_token_expires_at")
        if expires_at_str:
            expires_at = float(expires_at_str)
            remaining = expires_at - time.time()
            if remaining > 0:
                table.add_row(
                    "Access Token", f"[OK] Valid (expires in {int(remaining)}s)"
                )
            else:
                table.add_row("Access Token", "[EXPIRED] Will refresh automatically")
        else:
            table.add_row("Access Token", "[OK] Stored")
        table.add_row("Refresh Token", "[OK] Stored")
        console.print(table)
        print("\n[OK] Authenticated and ready to use!")
    else:
        table.add_row("Access Token", "[MISSING] Not found")
        table.add_row("Refresh Token", "[MISSING] Not found")
        console.print(table)
        print("\nRestart janito to run the authentication flow.")
        return 1

    return 0
