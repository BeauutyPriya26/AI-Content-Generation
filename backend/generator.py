import os
import time
from dotenv import load_dotenv

from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage

load_dotenv()

class ContentGenerator:
    def __init__(self, provider="anthropic"):
        self.default_provider = provider
        # Define priority order for fallbacks if the main one fails
        self.fallback_order = ["anthropic", "openai", "google", "groq"]

    def _get_llm(self, provider_name: str):
        """Initialize the LLM based on the selected provider."""
        try:
            if provider_name == "anthropic":
                api_key = os.getenv("ANTHROPIC_API_KEY")
                if not api_key: return None
                return ChatAnthropic(
                    model="claude-3-opus-20240229",
                    temperature=0.7,
                    api_key=api_key
                )

            elif provider_name == "groq":
                api_key = os.getenv("GROQ_API_KEY")
                if not api_key: return None
                return ChatGroq(
                    model="llama-3.1-8b-instant",
                    temperature=0.7,
                    api_key=api_key
                )
            
            elif provider_name == "openai":
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key: return None
                return ChatOpenAI(
                    model="gpt-4",
                    temperature=0.7,
                    api_key=api_key
                )
                
            elif provider_name == "google":
                api_key = os.getenv("GOOGLE_API_KEY")
                if not api_key: return None
                return ChatGoogleGenerativeAI(
                    model="gemini-pro",
                    temperature=0.7,
                    google_api_key=api_key
                )

            else:
                return None

        except Exception as e:
            print(f"Failed to initialize {provider_name}: {e}")
            return None

    def generate_content(self, prompt: str, provider: str = None) -> str:
        # Determine execution order: specific provider first, then fallbacks
        target_provider = provider if provider else self.default_provider
        
        # Build a unique list of providers to try, starting with target
        providers_to_try = [target_provider] + [p for p in self.fallback_order if p != target_provider]
        
        last_error = None
        
        messages = [
            SystemMessage(content="You are a professional content creator assistant."),
            HumanMessage(content=prompt)
        ]

        errors = {}
        for p_name in providers_to_try:
            print(f"Attempting generation with {p_name}...")
            llm = self._get_llm(p_name)
            
            if not llm:
                print(f"Skipping {p_name} (Not configured or failed init).")
                errors[p_name] = "Not configured (missing API key)"
                continue
                
            try:
                # Add simple timeout/retry logic here if needed, 
                # but LangChain usually handles some retries.
                response = llm.invoke(messages)
                return response.content
            except Exception as e:
                print(f"Error with {p_name}: {e}")
                errors[p_name] = str(e)
                # Continue to next provider
                time.sleep(1) # Brief pause before retry
        
        # If we get here, all failed
        error_msg = "; ".join([f"{k}: {v}" for k,v in errors.items()])
        raise RuntimeError(f"All providers failed. Details: {error_msg}")

