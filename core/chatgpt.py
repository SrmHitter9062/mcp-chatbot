from openai import OpenAI
from openai.types.chat import ChatCompletionMessage


class ChatGPT:
    def __init__(self, model: str):
        self.client = OpenAI()
        self.model = model

    def add_user_message(self, messages: list, message):
        user_message = {
            "role": "user",
            "content": message.content
            if isinstance(message, ChatCompletionMessage)
            else message,
        }
        messages.append(user_message)

    def add_assistant_message(self, messages: list, message):
        assistant_message = {
            "role": "assistant",
            "content": message.content
            if isinstance(message, ChatCompletionMessage)
            else message,
        }
        messages.append(assistant_message)

    def text_from_message(self, message: ChatCompletionMessage):
        if isinstance(message.content, str):
            return message.content
        elif isinstance(message.content, list):
            return "\n".join(
                [
                    block.text
                    for block in message.content
                    if hasattr(block, "type") and block.type == "text"
                ]
            )
        return str(message.content)

    def chat(
        self,
        messages,
        system=None,
        temperature=1.0,
        stop_sequences=None,
        tools=None,
        thinking=False,
        thinking_budget=1024,
    ):
        params = {
            "model": self.model,
            "max_tokens": 8000,
            "messages": messages,
            "temperature": temperature,
        }

        if stop_sequences:
            params["stop"] = stop_sequences

        if tools:
            params["tools"] = tools

        if system:
            # OpenAI requires system message to be in messages list
            system_message = {"role": "system", "content": system}
            messages_with_system = [system_message] + messages
            params["messages"] = messages_with_system

        response = self.client.chat.completions.create(**params)
        choice = response.choices[0]
        # Return a tuple: (message, finish_reason) for compatibility
        message = choice.message
        message.finish_reason = choice.finish_reason
        return message

