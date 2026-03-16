"""
Базовый класс для всех агентов с поддержкой MCP
"""

import os
import json
import subprocess
import requests
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class BaseMCPAgent:
    """Базовый агент, умеющий вызывать MCP-инструменты"""

    def __init__(self, mcp_config_path='configs/mcp_servers.json'):
        """
        Инициализация базового агента

        Args:
            mcp_config_path: путь к конфигурации MCP-серверов
        """
        # Загружаем конфигурацию MCP-серверов
        config_full_path = Path(__file__).parent.parent / mcp_config_path
        with open(config_full_path, 'r') as f:
            self.mcp_config = json.load(f)

        # Подставляем переменные из окружения в конфиг
        self._resolve_env_vars()

        self.clients = {}

    def _resolve_env_vars(self):
        """Заменяет ${VAR} на значения из переменных окружения"""
        import re

        def replace_env(match):
            var_name = match.group(1)
            return os.getenv(var_name, '')

        for server_name, config in self.mcp_config.get('mcpServers', {}).items():
            if 'env' in config:
                for key, value in config['env'].items():
                    if isinstance(value, str):
                        config['env'][key] = re.sub(r'\$\{(\w+)\}', replace_env, value)

    def call_mcp_tool(self, server_name, tool_name, arguments=None):
        """
        Вызывает MCP-инструмент

        Args:
            server_name: имя сервера из mcp_servers.json
            tool_name: название инструмента
            arguments: параметры вызова (словарь)

        Returns:
            результат от MCP-сервера
        """
        if arguments is None:
            arguments = {}

        if server_name not in self.mcp_config.get('mcpServers', {}):
            raise ValueError(f"Сервер {server_name} не найден в конфигурации")

        server_config = self.mcp_config['mcpServers'][server_name]

        # Для Apify MCP через HTTP
        if 'url' in server_config:
            url = server_config['url']
            headers = server_config.get('headers', {})

            # Формируем JSON-RPC запрос
            payload = {
                "jsonrpc": "2.0",
                "method": "tools/call",
                "params": {
                    "name": tool_name,
                    "arguments": arguments
                },
                "id": 1
            }

            try:
                response = requests.post(
                    url.rstrip('/') + '/message',
                    headers=headers,
                    json=payload,
                    timeout=60
                )

                if response.status_code == 200:
                    result = response.json()
                    if 'result' in result:
                        return result['result']
                    elif 'error' in result:
                        raise Exception(f"MCP error: {result['error']}")
                    else:
                        return result
                else:
                    raise Exception(f"HTTP error: {response.status_code}")

            except Exception as e:
                print(f"Ошибка при вызове MCP-инструмента: {e}")
                return None

        # Для локальных MCP-серверов (stdio)
        elif 'command' in server_config:
            # Здесь можно добавить поддержку stdio режима
            print(f"Локальные MCP-серверы пока не поддерживаются")
            return None

        else:
            print(f"Неподдерживаемый тип MCP-сервера")
            return None
