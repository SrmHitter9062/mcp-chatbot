from typing import Dict, Any
from core.chatgpt import ChatGPT
from mcp_client import MCPClient
from core.tools import ToolManager


class Chat:
    def __init__(self, chatgpt_service: ChatGPT, clients: dict[str, MCPClient]):
        self.chatgpt_service: ChatGPT = chatgpt_service
        self.clients: dict[str, MCPClient] = clients
        self.messages: list[Dict[str, Any]] = []

    async def _process_query(self, query: str):
        self.messages.append({"role": "user", "content": query})

    async def run(
        self,
        query: str,
    ) -> str:
        final_text_response = ""

        await self._process_query(query)

        while True:
            response = self.chatgpt_service.chat(
                messages=self.messages,
                tools=await ToolManager.get_all_tools(self.clients),
            )

            self.chatgpt_service.add_assistant_message(self.messages, response)

            # OpenAI uses finish_reason == "tool_calls" for tool use
            if hasattr(response, 'finish_reason') and response.finish_reason == "tool_calls":
                print(self.chatgpt_service.text_from_message(response))
                tool_result_parts = await ToolManager.execute_tool_requests(
                    self.clients, response
                )

                self.chatgpt_service.add_user_message(
                    self.messages, tool_result_parts
                )
            else:
                final_text_response = self.chatgpt_service.text_from_message(
                    response
                )
                break

        return final_text_response
