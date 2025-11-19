"""Core command execution and safety handling using built-in packages."""

import shlex
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class ExecutionResult:
    """Result of command execution using built-in types."""

    def __init__(self, success: bool, return_code: int, stdout: str, stderr: str, execution_time: float = 0.0):
        self.success = success
        self.return_code = return_code
        self.stdout = stdout
        self.stderr = stderr
        self.execution_time = execution_time


class CommandHistory:
    """Command history manager using built-in file operations."""

    def __init__(self, history_file: Optional[Path] = None):
        self.history_file = history_file or Path.home() / ".config" / "nl2cmd" / "history.json"
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.max_history = 100

    def add_command(self, query: str, command: str, result: ExecutionResult) -> None:
        """Add command to history."""
        history_entry = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "command": command,
            "success": result.success,
            "return_code": result.return_code,
            "execution_time": result.execution_time
        }

        # Load existing history
        history = self._load_history()
        history.append(history_entry)

        # Keep only recent entries
        if len(history) > self.max_history:
            history = history[-self.max_history:]

        # Save history
        self._save_history(history)

    def get_recent_commands(self, limit: int = 10) -> List[str]:
        """Get recent successful commands."""
        history = self._load_history()
        successful_commands = [
            entry["command"] for entry in history
            if entry.get("success", False)
        ]
        return successful_commands[-limit:]

    def _load_history(self) -> List[Dict[str, Any]]:
        """Load command history from file."""
        if not self.history_file.exists():
            return []

        try:
            import json
            with open(self.history_file, encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return []

    def _save_history(self, history: List[Dict[str, Any]]) -> None:
        """Save command history to file."""
        try:
            import json
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
        except Exception:
            pass  # Silently fail to save history


class CommandExecutor:
    """Secure command executor with safety checks."""

    def __init__(self, safety_config):
        self.safety_config = safety_config
        self.history = CommandHistory()

    def execute_command(self, command: str, query: str = "") -> ExecutionResult:
        """Execute command with safety checks and history tracking."""
        start_time = time.time()

        try:
            # Safety check first
            if not self._is_safe_command(command):
                return ExecutionResult(
                    success=False,
                    return_code=-1,
                    stdout="",
                    stderr="Command blocked by safety check",
                    execution_time=time.time() - start_time
                )

            # Parse command safely
            parsed_command = self._parse_command(command)
            if not parsed_command:
                return ExecutionResult(
                    success=False,
                    return_code=-1,
                    stdout="",
                    stderr="Failed to parse command",
                    execution_time=time.time() - start_time
                )

            # Execute command
            result = subprocess.run(
                parsed_command,
                capture_output=True,
                text=True,
                timeout=30,
                shell=False
            )

            execution_time = time.time() - start_time
            execution_result = ExecutionResult(
                success=result.returncode == 0,
                return_code=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                execution_time=execution_time
            )

            # Add to history
            if query:
                self.history.add_command(query, command, execution_result)

            return execution_result

        except subprocess.TimeoutExpired:
            return ExecutionResult(
                success=False,
                return_code=-1,
                stdout="",
                stderr="Command execution timeout (30 seconds)",
                execution_time=time.time() - start_time
            )
        except Exception as e:
            return ExecutionResult(
                success=False,
                return_code=-1,
                stdout="",
                stderr=f"Execution error: {str(e)}",
                execution_time=time.time() - start_time
            )

    def _is_safe_command(self, command: str) -> bool:
        """Check if command is safe to execute."""
        command_lower = command.lower()

        # Check for extremely dangerous patterns
        dangerous_patterns = [
            "rm -rf /",
            "rm -rf /*",
            "sudo rm -rf /",
            "mkfs",
            "fdisk",
            "format",
            "dd if=/dev/zero",
            ":(){ :|:& };:",
            "chmod -r 777 /",
            "chown -r root",
            "mv / /dev/null",
            "shutdown",
            "reboot",
            "halt"
        ]

        for pattern in dangerous_patterns:
            if pattern in command_lower:
                return False

        # Check for commands that require confirmation
        if self.safety_config.require_confirmation:
            risky_patterns = [
                "rm -rf",
                "sudo rm",
                "chmod 777",
                "chmod -r",
                "chown",
                "dd if=",
                "find . -delete",
                "git clean -fd",
                "git reset --hard"
            ]

            for pattern in risky_patterns:
                if pattern in command_lower:
                    # This would be handled by the CLI layer
                    return True

        return True

    def _parse_command(self, command: str) -> Optional[List[str]]:
        """Parse command string safely using shlex."""
        try:
            return shlex.split(command)
        except Exception:
            # Fallback to simple split if shlex fails
            return command.split()

    def get_safety_level(self, command: str) -> str:
        """Determine safety level of a command."""
        if not self._is_safe_command(command):
            return "danger"

        command_lower = command.lower()
        risky_patterns = [
            "rm -rf", "sudo", "chmod 777", "dd", "git clean", "git reset"
        ]

        for pattern in risky_patterns:
            if pattern in command_lower:
                return "warning"

        return "safe"

    def validate_command_syntax(self, command: str) -> Tuple[bool, str]:
        """Basic command syntax validation."""
        if not command.strip():
            return False, "Empty command"

        # Check for basic shell injection patterns
        suspicious_patterns = [
            "; rm",
            "&& rm",
            "| rm",
            "`rm",
            "$(rm",
            "rm *.*",
            "rm -rf *"
        ]

        for pattern in suspicious_patterns:
            if pattern in command.lower():
                return False, f"Suspicious pattern detected: {pattern}"

        return True, "Command syntax appears valid"

    def get_command_info(self, command: str) -> Dict[str, Any]:
        """Get detailed information about a command."""
        return {
            "command": command,
            "safety_level": self.get_safety_level(command),
            "syntax_valid": self.validate_command_syntax(command)[0],
            "estimated_risk": self._estimate_risk_level(command),
            "suggestions": self._get_safety_suggestions(command)
        }

    def _estimate_risk_level(self, command: str) -> str:
        """Estimate risk level based on command content."""
        risk_score = 0
        command_lower = command.lower()

        # Risk factors
        if "sudo" in command_lower:
            risk_score += 3
        if "rm" in command_lower and "rf" in command_lower:
            risk_score += 4
        if "chmod" in command_lower and "777" in command_lower:
            risk_score += 2
        if "dd" in command_lower:
            risk_score += 3
        if "/" in command and command.count("/") > 3:
            risk_score += 1

        if risk_score >= 5:
            return "high"
        elif risk_score >= 3:
            return "medium"
        elif risk_score >= 1:
            return "low"
        else:
            return "minimal"

    def _get_safety_suggestions(self, command: str) -> List[str]:
        """Get safety suggestions for the command."""
        suggestions = []
        command_lower = command.lower()

        if "rm -rf" in command_lower:
            suggestions.append("Consider using 'rm -i' for interactive deletion")
            suggestions.append("Double-check the target path")

        if "sudo" in command_lower:
            suggestions.append("Ensure you understand the command's effects")
            suggestions.append("Consider if sudo is really necessary")

        if "chmod 777" in command_lower:
            suggestions.append("Consider more restrictive permissions like 755 or 644")

        if "dd" in command_lower and "if=" in command_lower:
            suggestions.append("Double-check input and output files")
            suggestions.append("Consider adding 'bs=4M' for better performance")

        return suggestions
