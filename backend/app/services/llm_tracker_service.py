from __future__ import annotations

import hashlib
import re

import httpx

LITELLM_PRICING_URL = "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"
HF_MODELS_URL = "https://huggingface.co/api/models"

# Map litellm provider names to display names, cloud platforms, and what they're known for
PROVIDER_MAP = {
    "openai": {"name": "OpenAI", "cloud": ["Azure"], "known_for": "Best all-rounder, GPT-4o excels at general tasks, coding, and multimodal understanding"},
    "anthropic": {"name": "Anthropic", "cloud": ["AWS Bedrock", "GCP Vertex"], "known_for": "Best for complex reasoning, long-context tasks, coding, and safety-focused applications"},
    "azure": {"name": "Azure OpenAI", "cloud": ["Azure"], "known_for": "Enterprise-grade OpenAI models with Azure compliance, security, and regional availability"},
    "bedrock": {"name": "AWS Bedrock", "cloud": ["AWS Bedrock"], "known_for": "Managed access to multiple LLM providers within the AWS ecosystem"},
    "vertex_ai": {"name": "Google Vertex AI", "cloud": ["GCP Vertex"], "known_for": "Google's enterprise AI platform with Gemini models and MLOps integration"},
    "gemini": {"name": "Google", "cloud": ["GCP Vertex"], "known_for": "Best for multimodal tasks, long context (1M+ tokens), and Google ecosystem integration"},
    "cohere": {"name": "Cohere", "cloud": ["AWS Bedrock"], "known_for": "Best for RAG, reranking, embeddings, and enterprise search applications"},
    "mistral": {"name": "Mistral", "cloud": ["Azure", "AWS Bedrock"], "known_for": "Best open-weight models, strong at coding and multilingual tasks, efficient inference"},
    "groq": {"name": "Groq", "cloud": [], "known_for": "Fastest inference speeds with custom LPU chips, ideal for low-latency real-time applications"},
    "together_ai": {"name": "Together AI", "cloud": [], "known_for": "Best for running open-source models at scale with competitive pricing"},
    "fireworks_ai": {"name": "Fireworks", "cloud": [], "known_for": "Fast inference for open-source models, strong function calling and structured outputs"},
    "deepseek": {"name": "DeepSeek", "cloud": [], "known_for": "Best cost-to-performance ratio, strong at math, coding, and reasoning at very low cost"},
    "perplexity": {"name": "Perplexity", "cloud": [], "known_for": "Best for search-augmented generation, real-time web knowledge, and research queries"},
    "replicate": {"name": "Replicate", "cloud": [], "known_for": "Run any open-source model via API, great for image/video/audio generation models"},
    "anyscale": {"name": "Anyscale", "cloud": [], "known_for": "Scalable fine-tuning and serving of open-source LLMs on Ray"},
    "ollama": {"name": "Ollama (Local)", "cloud": [], "known_for": "Run LLMs locally on your machine, best for privacy-sensitive and offline use cases"},
    "huggingface": {"name": "HuggingFace", "cloud": [], "known_for": "Largest model hub, best for experimenting with open-source models and fine-tuning"},
    "databricks": {"name": "Databricks", "cloud": ["Azure", "AWS"], "known_for": "Enterprise data + AI platform, DBRX models optimized for data analytics workflows"},
    "ai21": {"name": "AI21", "cloud": ["AWS Bedrock"], "known_for": "Jamba models with Mamba architecture, strong at summarization and enterprise text tasks"},
    "sagemaker": {"name": "AWS SageMaker", "cloud": ["AWS SageMaker"], "known_for": "Full ML lifecycle platform, deploy and fine-tune any model on AWS infrastructure"},
    "xai": {"name": "xAI", "cloud": [], "known_for": "Grok models with real-time X/Twitter data access, strong at current events and humor"},
}

# Models we definitely want to show even if they don't match filters
PRIORITY_MODELS = {
    "gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-4", "gpt-3.5-turbo",
    "claude-3-5-sonnet-20241022", "claude-3-opus-20240229", "claude-3-haiku-20240307",
    "claude-opus-4-20250514", "claude-sonnet-4-20250514",
    "gemini/gemini-1.5-pro", "gemini/gemini-1.5-flash", "gemini/gemini-2.0-flash",
    "mistral/mistral-large-latest", "mistral/mistral-small-latest",
    "deepseek/deepseek-chat", "deepseek/deepseek-reasoner",
    "groq/llama-3.3-70b-versatile", "groq/llama-3.1-8b-instant",
    "together_ai/meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo",
}


async def fetch_litellm_pricing() -> dict:
    """Fetch model pricing data from LiteLLM GitHub."""
    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            resp = await client.get(LITELLM_PRICING_URL)
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return {}


async def fetch_hf_llm_models(limit: int = 100) -> list[dict]:
    """Fetch trending text-generation models from HuggingFace."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.get(
                HF_MODELS_URL,
                params={
                    "pipeline_tag": "text-generation",
                    "sort": "trendingScore",
                    "direction": -1,
                    "limit": limit,
                },
            )
            resp.raise_for_status()
            return resp.json()
    except Exception:
        return []


def _clean_model_name(key: str) -> str:
    """Extract a clean display name from litellm model key."""
    # Remove provider prefix
    name = key
    for prefix in PROVIDER_MAP:
        if name.startswith(prefix + "/"):
            name = name[len(prefix) + 1:]
            break
    return name


def _match_score(name_a: str, name_b: str) -> float:
    """Simple similarity for model name matching."""
    a = name_a.lower().replace("-", "").replace("_", "").replace("/", "").replace(".", "")
    b = name_b.lower().replace("-", "").replace("_", "").replace("/", "").replace(".", "")
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.8
    return 0.0


def build_llm_catalog(pricing_data: dict, hf_models: list[dict]) -> list[dict]:
    """Merge pricing + HF data into a unified LLM catalog."""
    models = {}

    # Process LiteLLM pricing
    for key, info in pricing_data.items():
        if key.startswith("sample_spec") or not isinstance(info, dict):
            continue

        provider_key = info.get("litellm_provider", "")
        input_cost = info.get("input_cost_per_token")
        output_cost = info.get("output_cost_per_token")

        # Skip models without pricing
        if input_cost is None and output_cost is None and key not in PRIORITY_MODELS:
            continue

        # Skip embedding/image/audio models
        mode = info.get("mode", "")
        if mode in ("embedding", "image_generation", "audio_transcription", "audio_speech", "moderation"):
            continue

        provider_info = PROVIDER_MAP.get(provider_key, {"name": provider_key or "Unknown", "cloud": []})
        display_name = _clean_model_name(key)
        max_input = info.get("max_input_tokens") or info.get("max_tokens") or 0
        max_output = info.get("max_output_tokens") or 0

        # Cost per million tokens
        input_cost_m = round(input_cost * 1_000_000, 2) if input_cost else None
        output_cost_m = round(output_cost * 1_000_000, 2) if output_cost else None

        model_id = hashlib.md5(key.encode()).hexdigest()[:12]

        models[key] = {
            "id": model_id,
            "key": key,
            "name": display_name,
            "provider": provider_info["name"],
            "provider_key": provider_key,
            "input_cost_per_million": input_cost_m,
            "output_cost_per_million": output_cost_m,
            "max_input_tokens": max_input,
            "max_output_tokens": max_output,
            "context_window": max_input + max_output,
            "supports_vision": info.get("supports_vision", False),
            "supports_function_calling": info.get("supports_function_calling", False),
            "supports_reasoning": info.get("supports_reasoning", False),
            "supports_streaming": info.get("supports_streaming", True),
            "cloud_availability": provider_info["cloud"],
            "hf_downloads": 0,
            "hf_likes": 0,
            "trending_score": 0,
            "is_priority": key in PRIORITY_MODELS,
            "known_for": provider_info.get("known_for", ""),
        }

    # Enrich with HuggingFace data
    for hf in hf_models:
        hf_id = hf.get("modelId") or hf.get("id", "")
        hf_name = hf_id.lower().replace("/", "").replace("-", "")
        downloads = hf.get("downloads", 0) or 0
        likes = hf.get("likes", 0) or 0
        trending = hf.get("trendingScore", 0) or 0

        # Try to match with existing models
        best_match = None
        best_score = 0
        for key, model in models.items():
            score = _match_score(model["name"], hf_id)
            if score > best_score:
                best_score = score
                best_match = key

        if best_match and best_score >= 0.8:
            models[best_match]["hf_downloads"] = max(models[best_match]["hf_downloads"], downloads)
            models[best_match]["hf_likes"] = max(models[best_match]["hf_likes"], likes)
            models[best_match]["trending_score"] = max(models[best_match]["trending_score"], trending)
        else:
            # Add as HF-only model
            model_id = hashlib.md5(hf_id.encode()).hexdigest()[:12]
            author = hf_id.split("/")[0] if "/" in hf_id else ""
            models[f"hf:{hf_id}"] = {
                "id": model_id,
                "key": f"hf:{hf_id}",
                "name": hf_id,
                "provider": author or "Open Source",
                "provider_key": "huggingface",
                "input_cost_per_million": None,
                "output_cost_per_million": None,
                "max_input_tokens": 0,
                "max_output_tokens": 0,
                "context_window": 0,
                "supports_vision": False,
                "supports_function_calling": False,
                "supports_reasoning": False,
                "supports_streaming": True,
                "cloud_availability": [],
                "hf_downloads": downloads,
                "hf_likes": likes,
                "trending_score": trending,
                "is_priority": False,
            }

    result = list(models.values())
    # Sort: priority first, then by provider name
    result.sort(key=lambda x: (not x["is_priority"], x["provider"], x["name"]))
    return result
