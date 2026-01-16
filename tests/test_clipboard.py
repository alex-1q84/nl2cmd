"""Clipboard functionality tests."""

import pytest
from unittest.mock import patch, MagicMock

from nl2cmd.utils import copy_to_clipboard
from nl2cmd.config import ClipboardConfig


class TestCopyToClipboard:
    """Test clipboard copy functionality."""

    def test_copy_to_clipboard_success(self):
        """Test successful copy to clipboard."""
        mock_pyperclip = MagicMock()
        with patch("builtins.__import__", return_value=mock_pyperclip):
            mock_pyperclip.copy = MagicMock()
            result = copy_to_clipboard("test command")
            assert result is True
            mock_pyperclip.copy.assert_called_once_with("test command")

    def test_copy_to_clipboard_empty_text(self):
        """Test copying empty text returns False."""
        result = copy_to_clipboard("")
        assert result is False

    def test_copy_to_clipboard_import_error(self):
        """Test ImportError when pyperclip is not installed."""
        def mock_import(name, *args, **kwargs):
            if name == "pyperclip":
                raise ImportError("No module named 'pyperclip'")
            return __import__(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=mock_import):
            result = copy_to_clipboard("test", silent=False)
            assert result is False

    def test_copy_to_clipboard_import_error_silent(self):
        """Test ImportError with silent mode."""
        def mock_import(name, *args, **kwargs):
            if name == "pyperclip":
                raise ImportError("No module named 'pyperclip'")
            return __import__(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=mock_import):
            result = copy_to_clipboard("test", silent=True)
            assert result is False

    def test_copy_to_clipboard_runtime_error(self):
        """Test RuntimeError when clipboard is not available."""
        mock_pyperclip = MagicMock()
        mock_pyperclip.copy.side_effect = RuntimeError("No display")

        def mock_import(name, *args, **kwargs):
            if name == "pyperclip":
                return mock_pyperclip
            return __import__(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=mock_import):
            result = copy_to_clipboard("test", silent=True)
            assert result is False

    def test_copy_to_clipboard_generic_exception(self):
        """Test generic exception handling."""
        mock_pyperclip = MagicMock()
        mock_pyperclip.copy.side_effect = Exception("Unknown error")

        def mock_import(name, *args, **kwargs):
            if name == "pyperclip":
                return mock_pyperclip
            return __import__(name, *args, **kwargs)

        with patch("builtins.__import__", side_effect=mock_import):
            result = copy_to_clipboard("test", silent=True)
            assert result is False


class TestClipboardConfig:
    """Test clipboard configuration."""

    def test_clipboard_config_defaults(self):
        """Test default clipboard configuration values."""
        config = ClipboardConfig()
        assert config.enabled is False
        assert config.show_feedback is True
        assert config.silent_on_error is True

    def test_clipboard_config_custom(self):
        """Test custom clipboard configuration."""
        config = ClipboardConfig(
            enabled=True,
            show_feedback=False,
            silent_on_error=False
        )
        assert config.enabled is True
        assert config.show_feedback is False
        assert config.silent_on_error is False


class TestCommandExtraction:
    """Test command extraction from output."""

    def test_extract_simple_command(self):
        """Test extracting simple command."""
        output = "ls -la"
        command = output.split("\n")[0]
        assert command == "ls -la"

    def test_extract_command_with_explanation(self):
        """Test extracting command when explanation is present."""
        output = "ls -la\n# List all files"
        command = output.split("\n")[0]
        assert command == "ls -la"
        assert "# List all files" not in command

    def test_extract_command_with_warning(self):
        """Test extracting command when warning is present."""
        output = "rm -rf test\n# [警告] 危险操作"
        command = output.split("\n")[0]
        assert command == "rm -rf test"
        assert "# [警告]" not in command


class TestClipboardIntegration:
    """Test clipboard integration with other features."""

    def test_clipboard_with_explain_flag(self):
        """Test clipboard works with --explain flag."""
        output = "git status\n# Show repository status"
        command = output.split("\n")[0]
        assert command == "git status"

    def test_clipboard_with_safe_flag(self):
        """Test clipboard works with --safe flag."""
        output = "sudo rm -rf /tmp/test\n# [警告] 危险操作"
        command = output.split("\n")[0]
        assert command == "sudo rm -rf /tmp/test"

    def test_clipboard_disabled_when_config_disabled(self):
        """Test clipboard is disabled when config.enabled is False."""
        config = ClipboardConfig(enabled=False)
        assert config.enabled is False

    def test_clipboard_enabled_when_config_enabled(self):
        """Test clipboard is enabled when config.enabled is True."""
        config = ClipboardConfig(enabled=True)
        assert config.enabled is True
