"""
Configuration settings for the Streamlit LLaMA Chat application
"""

import os
from typing import Dict, Any

# Model Configuration
DEFAULT_MODEL_NAME = "microsoft/DialoGPT-medium"  # Fallback model (smaller, more accessible)
# Alternative models to consider (uncomment one to use):
# DEFAULT_MODEL_NAME = "meta-llama/Llama-2-7b-chat-hf"  # Requires Hugging Face access token
# DEFAULT_MODEL_NAME = "huggingface/CodeBERTa-small-v1"  # For code-focused tasks
# DEFAULT_MODEL_NAME = "microsoft/DialoGPT-large"  # Larger conversation model

# Generation Parameters
DEFAULT_MAX_TOKENS = 512
DEFAULT_TEMPERATURE = 0.7
DEFAULT_TOP_P = 0.9
DEFAULT_TOP_K = 50

# Context and Input Limits
MAX_INPUT_LENGTH = 2048
MAX_CONTEXT_LENGTH = 4000

# Streamlit Configuration
STREAMLIT_CONFIG = {
    "page_title": "🦙 LLaMA Chat Assistant",
    "page_icon": "🦙",
    "layout": "wide",
    "initial_sidebar_state": "expanded"
}

# Logging Configuration
LOGGING_CONFIG = {
    "log_level": "INFO",
    "log_dir": "logs",
    "max_log_files": 10,
    "log_retention_days": 30,
    "enable_conversation_logging": True,
    "enable_feedback_logging": True,
    "enable_system_logging": True
}

# Model Loading Configuration
MODEL_CONFIG = {
    "use_4bit_quantization": True,  # Reduces memory usage
    "load_in_8bit": False,  # Alternative quantization (set to True if 4bit fails)
    "torch_dtype": "auto",  # Let the library decide the best dtype
    "trust_remote_code": False,  # Set to True for custom models
    "device_map": "auto",  # Automatic device placement
    "low_cpu_mem_usage": True,  # Optimize memory usage
    "use_cache": True  # Enable caching for faster inference
}

# UI Configuration
UI_CONFIG = {
    "theme": "dark",  # or "light"
    "show_model_info": True,
    "show_generation_params": True,
    "enable_chat_export": True,
    "enable_feedback": True,
    "max_chat_history_display": 50,
    "enable_conversation_starters": True
}

# Performance Configuration
PERFORMANCE_CONFIG = {
    "max_concurrent_requests": 1,  # Number of concurrent inference requests
    "request_timeout": 300,  # Timeout in seconds
    "enable_streaming": True,  # Enable streaming responses
    "chunk_size": 10,  # Characters per streaming chunk
    "enable_gpu_memory_optimization": True
}

# Security Configuration
SECURITY_CONFIG = {
    "enable_input_validation": True,
    "max_input_length": 2000,  # Character limit for user input
    "blocked_patterns": [  # Patterns to block in user input
        r"<script.*?>.*?</script>",  # Basic XSS protection
        r"javascript:",
        r"data:.*base64"
    ],
    "rate_limiting": {
        "enabled": False,  # Set to True to enable rate limiting
        "max_requests_per_minute": 30,
        "max_requests_per_hour": 200
    }
}

# File Paths
PATHS = {
    "models_cache": os.path.expanduser("~/.cache/huggingface/hub"),
    "logs_dir": "logs",
    "data_dir": "data",
    "temp_dir": "temp",
    "exports_dir": "exports"
}

# Environment Variables (with defaults)
def get_env_config() -> Dict[str, Any]:
    """Get configuration from environment variables with fallbacks"""
    return {
        "model_name": os.getenv("LLAMA_MODEL_NAME", DEFAULT_MODEL_NAME),
        "max_tokens": int(os.getenv("LLAMA_MAX_TOKENS", DEFAULT_MAX_TOKENS)),
        "temperature": float(os.getenv("LLAMA_TEMPERATURE", DEFAULT_TEMPERATURE)),
        "hf_token": os.getenv("HUGGINGFACE_TOKEN"),  # For accessing private models
        "openai_api_key": os.getenv("OPENAI_API_KEY"),  # If using OpenAI as fallback
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
        "enable_telemetry": os.getenv("ENABLE_TELEMETRY", "false").lower() == "true"
    }

# Model-specific configurations
MODEL_CONFIGS = {
    "microsoft/DialoGPT-medium": {
        "max_length": 1000,
        "pad_token_id": 50256,
        "eos_token_id": 50256,
        "temperature": 0.7,
        "do_sample": True
    },
    "meta-llama/Llama-2-7b-chat-hf": {
        "max_length": 4096,
        "temperature": 0.6,
        "top_p": 0.9,
        "repetition_penalty": 1.1,
        "do_sample": True
    },
    "microsoft/DialoGPT-large": {
        "max_length": 1000,
        "pad_token_id": 50256,
        "eos_token_id": 50256,
        "temperature": 0.7,
        "do_sample": True
    }
}

# Feature Flags
FEATURES = {
    "enable_model_switching": True,
    "enable_conversation_templates": True,
    "enable_batch_processing": False,
    "enable_voice_input": False,  # Future feature
    "enable_image_input": False,  # Future feature
    "enable_web_search": False,  # Future feature
    "enable_document_upload": False,  # Future feature
    "enable_code_execution": False,  # Security risk - keep disabled
    "enable_model_fine_tuning": False,  # Advanced feature
}

# Error Messages
ERROR_MESSAGES = {
    "model_load_failed": "Failed to load the model. Please check your configuration and try again.",
    "generation_failed": "Failed to generate response. Please try again.",
    "invalid_input": "Invalid input. Please check your message and try again.",
    "rate_limited": "Too many requests. Please wait before sending another message.",
    "timeout": "Request timed out. Please try again.",
    "gpu_memory_error": "GPU memory insufficient. Try reducing max_tokens or enable quantization.",
    "connection_error": "Connection error. Please check your internet connection."
}

# Success Messages
SUCCESS_MESSAGES = {
    "model_loaded": "Model loaded successfully!",
    "conversation_exported": "Conversation exported successfully!",
    "settings_saved": "Settings saved successfully!",
    "feedback_submitted": "Thank you for your feedback!"
}

def get_model_config(model_name: str) -> Dict[str, Any]:
    """
    Get model-specific configuration
    
    Args:
        model_name: Name of the model
        
    Returns:
        Model configuration dictionary
    """
    return MODEL_CONFIGS.get(model_name, MODEL_CONFIGS["microsoft/DialoGPT-medium"])

def validate_config() -> bool:
    """
    Validate configuration settings
    
    Returns:
        True if configuration is valid, False otherwise
    """
    try:
        # Check if required directories exist or can be created
        for path_key, path_value in PATHS.items():
            if not os.path.exists(path_value):
                os.makedirs(path_value, exist_ok=True)
        
        # Validate numeric ranges
        assert 0 < DEFAULT_TEMPERATURE <= 2.0, "Temperature must be between 0 and 2"
        assert 0 < DEFAULT_TOP_P <= 1.0, "Top-p must be between 0 and 1"
        assert DEFAULT_TOP_K > 0, "Top-k must be positive"
        assert DEFAULT_MAX_TOKENS > 0, "Max tokens must be positive"
        
        return True
        
    except Exception as e:
        print(f"Configuration validation failed: {e}")
        return False

# Initialize configuration validation
if __name__ == "__main__":
    if validate_config():
        print("Configuration is valid!")
    else:
        print("Configuration validation failed!")