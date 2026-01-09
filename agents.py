from pydantic import BaseModel
from litellm import completion
from typing import Literal, Optional
import json

from prompts import *

class AgentResponse(BaseModel):
    type: Literal["publish", "noop"]
    text: str
    description: Optional[str] = None

class Agent:

    def __init__(self, name: str, description: str):
        self.name = name
        self.prompt = system_prompt_prefix + "\n\n" + description
        self.messages = []
    
    def __str__(self):
        return self.name
    
    def __repr__(self):
        return self.name

    def message(self, msg):
        if not self.messages:
            initial_messages = [
                    {
                        "role": "system",
                        "content": self.prompt,
                    },
                    {
                        "role": "user",
                        "content": msg,
                    }
            ]
            response = completion(
                model="anthropic/claude-sonnet-4-5",
                messages=initial_messages,
                response_format=AgentResponse,
                )
            if response is not None:
                response_text = response.choices[0].message.content
                response_content = json.loads(response_text)
            self.messages = initial_messages + [{"role": "assistant", "content": response_text}]
        else:
            response = completion(
                    model="anthropic/claude-sonnet-4-5",
                    messages=self.messages + [
                        {
                            "role": "user",
                            "content": msg,
                        }
                    ],
                    response_format=AgentResponse,
                )
            if response is not None:
                response_text = response.choices[0].message.content
                response_content = json.loads(response_text)
            self.messages.append({"role": "assistant", "content": response_text})
    
        return response_content

        

