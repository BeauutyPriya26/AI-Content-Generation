import os
from dotenv import load_dotenv

from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()


class ContentGenerator:
    def __init__(self, provider="anthropic"):
        self.provider = provider
        self.llm = self._initialize_llm()

    def _initialize_llm(self):
        """Initialize the LLM based on the selected provider."""
        try:
            # ---------- ANTHROPIC ----------
            if self.provider == "anthropic":
                api_key = os.getenv("ANTHROPIC_API_KEY")
                if not api_key:
                    raise ValueError("ANTHROPIC_API_KEY not found.")

                return ChatAnthropic(
                    model="claude-3-opus-20240229",
                    temperature=0.7,
                    api_key=api_key
                )

            # ---------- GROQ ----------
            elif self.provider == "groq":
                api_key = os.getenv("GROQ_API_KEY")
                if not api_key:
                    raise ValueError("GROQ_API_KEY not found.")

                return ChatGroq(
                    model="llama-3.1-8b-instant",
                    temperature=0.7,
                    api_key=api_key
                )

            else:
                raise ValueError(f"Unsupported provider: {self.provider}")

        except Exception as e:
            raise RuntimeError(f"Failed to initialize LLM ({self.provider}): {e}")

    def generate_content(self, prompt: str) -> str:
        messages = [
            SystemMessage(content="You are a professional content creator assistant."),
            HumanMessage(content=prompt)
        ]

        response = self.llm.invoke(messages)
        return response.content
