# Multi-Provider LLM Integration Guide

This guide outlines how to extend the `LLMRegistry` in this project to support alternative LLM providers like Anthropic, Groq, and Google (Gemini) in addition to the default OpenAI integration.

## 1. Configure Environment Variables and Settings

First, add the required API keys to your configuration. 

### Update `.env` (or `.env.development`, `.env.production`)
Add the API keys for the new providers:
```env
# Multi-Provider Keys
ANTHROPIC_API_KEY=your-anthropic-api-key
GROQ_API_KEY=your-groq-api-key
GOOGLE_API_KEY=your-google-api-key
```

### Update `app/core/config.py`
Add the configuration variables inside the `Settings` class:
```python
# app/core/config.py

# Add to Settings.__init__ under LangGraph Configuration:
self.ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
self.GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
self.GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
```

---

## 2. Install Dependencies

Install the respective LangChain integration packages:
```bash
pip install langchain-anthropic langchain-groq langchain-google-genai
```
Or add them to your `pyproject.toml` dependencies.

---

## 3. Extend `LLMRegistry`

Update the `app/services/llm/registry.py` file to import the new Chat client classes and configure model mapping.

### Required Imports
```python
# app/services/llm/registry.py

from langchain_anthropic import ChatAnthropic
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
```

### Define Registry Entries
Add new models representing the respective providers into the `LLMS` list:
```python
class LLMRegistry:
    LLMS: List[Dict[str, Any]] = [
        # OpenAI Models
        {
            "name": "gpt-5-mini",
            "provider": "openai",
            "llm": ChatOpenAI(
                model="gpt-5-mini",
                api_key=_API_KEY,
                model_kwargs=_TOKEN_LIMIT,
            ),
        },
        # Anthropic Models
        {
            "name": "claude-3-5-sonnet",
            "provider": "anthropic",
            "llm": ChatAnthropic(
                model="claude-3-5-sonnet-20241022",
                api_key=SecretStr(settings.ANTHROPIC_API_KEY),
                max_tokens=settings.MAX_TOKENS,
            ),
        },
        # Groq Models
        {
            "name": "llama-3.3-70b-groq",
            "provider": "groq",
            "llm": ChatGroq(
                model="llama-3.3-70b-versatile",
                api_key=SecretStr(settings.GROQ_API_KEY),
            ),
        },
        # Google Gemini Models
        {
            "name": "gemini-2.0-flash",
            "provider": "google",
            "llm": ChatGoogleGenerativeAI(
                model="gemini-2.0-flash",
                api_key=SecretStr(settings.GOOGLE_API_KEY),
            ),
        },
    ]
```

### Support Custom Overrides (`get` method)
Modify the `get` method to handle instantiating the correct class dynamically when custom arguments are supplied:
```python
    @classmethod
    def get(cls, model_name: str, **kwargs) -> BaseChatModel:
        model_entry = next((e for e in cls.LLMS if e["name"] == model_name), None)

        if not model_entry:
            available = ", ".join(e["name"] for e in cls.LLMS)
            raise ValueError(f"model '{model_name}' not found in registry. available models: {available}")

        if kwargs:
            logger.debug("creating_llm_with_custom_args", model_name=model_name, custom_args=list(kwargs.keys()))
            provider = model_entry.get("provider", "openai")
            
            if provider == "anthropic":
                return ChatAnthropic(
                    model=model_name,
                    api_key=SecretStr(settings.ANTHROPIC_API_KEY),
                    **kwargs
                )
            elif provider == "groq":
                return ChatGroq(
                    model=model_name,
                    api_key=SecretStr(settings.GROQ_API_KEY),
                    **kwargs
                )
            elif provider == "google":
                return ChatGoogleGenerativeAI(
                    model=model_name,
                    api_key=SecretStr(settings.GOOGLE_API_KEY),
                    **kwargs
                )
            else:
                return ChatOpenAI(
                    model=model_name, 
                    api_key=_API_KEY, 
                    **kwargs
                )

        logger.debug("using_default_llm_instance", model_name=model_name)
        return model_entry["llm"]
```

---

## 4. Verification and Usage

You can change the default model in your `.env` to point to a model from any of these providers:
```env
DEFAULT_LLM_MODEL=claude-3-5-sonnet
```
Because the `LLMService` relies on the `LLMRegistry.get` method to retrieve the default model and fallbacks, it will automatically load, use, and failover across the multi-provider models seamlessly.
