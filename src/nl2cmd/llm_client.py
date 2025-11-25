"""Minimal LLM client implementation using OpenAI API."""

from typing import Any, Dict, Optional

from openai import OpenAI

from .config import LLMConfig


class SimpleLLMClient:
    """Simplified LLM client for pure command generation."""

    def __init__(self, config: LLMConfig) -> None:
        self.client = OpenAI(api_key=config.api_key, base_url=config.base_url)
        self.model = config.model
        self.timeout = config.timeout

    def generate_command(
        self, query: str, context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Generate command from natural language query."""
        prompt = self._build_prompt(query, context or {})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """你是一个专业的命令行工具助手。请根据用户描述生成准确的shell命令。

要求：
1. 只生成一个最合适的命令，不要多个选项
2. 命令要安全且实用
3. 严格按格式回复：命令: <command>\n说明: <explanation>
4. 不要包含多余的解释、建议或其他内容
5. 优先考虑当前工作目录的上下文信息
6. 如果查询不明确或存在风险，可以生成空命令并在说明中说明""",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                timeout=self.timeout,
                max_tokens=200,
            )

            content = response.choices[0].message.content
            return self._parse_response(content or "")

        except Exception as e:
            return {
                "command": "",
                "explanation": f"API调用失败: {str(e)}",
                "safety_level": "error",
            }

    def _build_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt with context information."""
        prompt = f"需求: {query}\n\n"

        # Add relevant context
        context_info = []
        if context.get("current_directory"):
            context_info.append(f"当前目录: {context['current_directory']}")
        if context.get("is_git_repo"):
            context_info.append("这是一个Git仓库")

        if context_info:
            prompt += "上下文: " + "; ".join(context_info) + "\n"

        prompt += "\n请生成对应的shell命令："
        return prompt

    def _parse_response(self, content: str) -> Dict[str, Any]:
        """Parse LLM response and extract command and explanation."""
        lines = content.strip().split("\n")
        command = ""
        explanation = ""

        for line in lines:
            if line.startswith("命令:"):
                command = line.replace("命令:", "").strip()
            elif line.startswith("说明:"):
                explanation = line.replace("说明:", "").strip()

        # If no explicit command format, try to extract the first line as command
        if not command and not explanation:
            # Look for command-like patterns
            lines = content.strip().split("\n")
            for line in lines:
                line = line.strip()
                # Skip empty lines and obvious explanations
                if (
                    line
                    and not line.startswith("#")
                    and not line.startswith("说明")
                    and not line.startswith("这里")
                ):
                    command = line
                    break

        # If still no command found, the response might be just an explanation
        if not command and explanation:
            # The explanation might actually be the command
            command = explanation
            explanation = ""

        return {
            "command": command,
            "explanation": explanation,
            "safety_level": self._check_safety(command) if command else "safe",
        }

    def _check_safety(self, command: str) -> str:
        """Basic safety check for generated command."""
        if not command:
            return "safe"

        # List of dangerous command patterns
        danger_patterns = [
            "rm -rf /",
            "sudo rm",
            "format",
            "fdisk",
            "mkfs",
            ":(){ :|;& };:",
            "chmod -R 777 /",
            "dd if=/dev/zero",
            "> /dev/sda",
            "mv ~ /dev/null",
        ]

        for pattern in danger_patterns:
            if pattern in command:
                return "danger"

        # Check for potentially risky commands that need confirmation
        risky_patterns = [
            "rm -rf",
            "sudo",
            "chmod 777",
            "chown",
            "dd",
            "find . -delete",
        ]

        for pattern in risky_patterns:
            if pattern in command:
                return "warning"

        return "safe"
