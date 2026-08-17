"""onedriver plugin - /onedrive shell command handler.

Authentication is initiated automatically when the plugin loads (see the
plugin's ``on_start``), so there is no ``/onedrive auth`` command.

Usage:
    /onedrive logout   - Clear stored OneDrive tokens
    /onedrive status   - Show OneDrive authentication status
    /onedrive help     - Show this help
"""

from janito.shell.cmds.base import CmdHandler

from ..auth import (
    handle_onedrive_logout,
    handle_onedrive_status,
)


class OnedriveCmdHandler(CmdHandler):
    """Command handler for /onedrive."""

    @property
    def name(self) -> str:
        return "/onedrive"

    def handle(self, shell, user_input: str) -> bool:
        """Handle the /onedrive command.

        Args:
            shell: The interactive shell instance.
            user_input: The raw user input.

        Returns:
            True if the input was a /onedrive command, False otherwise.
        """
        if not user_input.lower().startswith(self.name.lower()):
            return False

        parts = user_input.strip().split()
        if len(parts) == 1:
            self._print_usage()
            return True

        subcommand = parts[1].lower()
        if subcommand == "logout":
            handle_onedrive_logout()
        elif subcommand == "status":
            handle_onedrive_status()
        elif subcommand == "help":
            self._print_usage()
        else:
            print(f"Unknown /onedrive subcommand: {subcommand}")
            self._print_usage()
        return True

    def _print_usage(self) -> None:
        """Print usage information for /onedrive."""
        print("Usage:")
        print("  /onedrive logout  - Clear stored OneDrive tokens")
        print("  /onedrive status  - Show OneDrive authentication status")
        print("  /onedrive help    - Show this help")
        print()
        print("Authentication runs automatically on startup when the")
        print("azure_client_id secret is configured; set it with:")
        print("  janito --set-secret azure_client_id=your-client-id")
        print("Then restart janito.")


# Registered by the plugin manager via the plugin's CMD_HANDLERS list.
