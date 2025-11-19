"""Minimal LLM client implementation using OpenAI API."""

from typing import Any, Dict, List, Optional

from openai import OpenAI


class SimpleLLMClient:
    """Simplified LLM client for command generation."""

    def __init__(self, config):
        self.client = OpenAI(
            api_key=config.api_key,
            base_url=config.base_url
        )
        self.model = config.model
        self.timeout = config.timeout

    def generate_command(self, query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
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
1. 只生成一个最合适的命令
2. 命令要安全且实用
3. 格式严格遵循：命令: <command>\n说明: <explanation>
4. 不要包含多余的解释或建议
5. 考虑当前目录和Git状态等上下文信息"""
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                timeout=self.timeout,
                max_tokens=300
            )

            content = response.choices[0].message.content
            return self._parse_response(content)

        except Exception as e:
            return {
                "command": "",
                "explanation": f"API调用失败: {str(e)}",
                "safety_level": "error",
                "confidence": 0.0
            }

    def _build_prompt(self, query: str, context: Dict[str, Any]) -> str:
        """Build prompt with context information."""
        prompt = f"请为以下需求生成对应的命令行命令：{query}\n\n"

        if context.get("current_directory"):
            prompt += f"当前目录: {context['current_directory']}\n"

        if context.get("is_git_repo"):
            prompt += "这是一个Git仓库\n"

        if context.get("os_info"):
            prompt += f"操作系统: {context['os_info']}\n"

        prompt += "\n请严格按以下格式回复：\n命令: <生成的命令>\n说明: <命令说明>"
        return prompt

    def _parse_response(self, content: str) -> Dict[str, Any]:
        """Parse LLM response and extract command and explanation."""
        lines = content.strip().split('\n')
        command = ""
        explanation = ""

        for line in lines:
            if line.startswith("命令:"):
                command = line.replace("命令:", "").strip()
            elif line.startswith("说明:"):
                explanation = line.replace("说明:", "").strip()

        return {
            "command": command,
            "explanation": explanation,
            "safety_level": self._check_safety(command),
            "confidence": 0.8 if command else 0.0
        }

    def _check_safety(self, command: str) -> str:
        """Basic safety check for generated command."""
        if not command:
            return "error"

        # List of dangerous command patterns
        danger_patterns = [
            "rm -rf /",
            "sudo rm",
            "format",
            "fdisk",
            "mkfs",
            ":(){ :|:& };:",
            "chmod -R 777 /",
            "dd if=/dev/zero",
            "> /dev/sda",
            "mv ~ /dev/null"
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
            "find . -delete"
        ]

        for pattern in risky_patterns:
            if pattern in command:
                return "warning"

        return "safe"

    def get_command_suggestion(self, partial_input: str, history: List[str]) -> Dict[str, Any]:
        """Get command suggestions based on partial input and history."""
        if not history:
            return {"suggestions": [], "confidence": 0.0}

        # Simple suggestion based on recent similar commands
        relevant_history = [cmd for cmd in history[-5:] if partial_input.lower() in cmd.lower()]

        return {
            "suggestions": relevant_history[:3],
            "confidence": 0.6 if relevant_history else 0.0
        }
