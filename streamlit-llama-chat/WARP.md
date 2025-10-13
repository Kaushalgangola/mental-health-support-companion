# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Common Commands

### Environment Setup
```powershell
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```powershell
# Start the Streamlit app
streamlit run app.py

# Run on specific port
streamlit run app.py --server.port 8502

# Run with debug logging
$env:LOG_LEVEL="DEBUG"; streamlit run app.py
```

### Development and Testing
```powershell
# Install development dependencies
pip install pytest black flake8

# Run tests (if test directory exists)
pytest tests/

# Format code
black .

# Lint code
flake8 .

# Check model configuration
python config.py
```

### Model Management
```powershell
# Set different model via environment variable
$env:LLAMA_MODEL_NAME="microsoft/DialoGPT-large"; streamlit run app.py

# Set Hugging Face token for private models
$env:HUGGINGFACE_TOKEN="your_token_here"

# Enable GPU acceleration (if CUDA available)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## High-Level Architecture

### Core Components

**Frontend (Streamlit)**
- `app.py`: Main Streamlit application handling UI, session state, and user interactions
- Manages chat interface, sidebar controls, and real-time streaming display
- Coordinates between backend components through session state

**Backend Logic**
- `backend/chat_handler.py`: Central orchestrator for chat flow and conversation management
- Handles context preparation, conversation history truncation, and response streaming
- Manages conversation state and user feedback processing

**Model Engine**
- `models/llama_model.py`: Wrapper for HuggingFace Transformers integration
- Supports multiple model types (LLaMA, DialoGPT) with automatic quantization
- Implements streaming text generation and batch processing capabilities

**Data Layer**
- `data/logger.py`: Comprehensive logging system for conversations, feedback, and system events
- `data/templates.py`: Prompt template management with task-specific and system prompts
- Session tracking and conversation export functionality

### Key Architectural Patterns

**Session State Management**
- Streamlit session state maintains conversation history, model instances, and user preferences
- Each component accesses shared state through `st.session_state`
- Model and handler instances persist across interactions for performance

**Streaming Response Architecture**
- Real-time text generation using `TextIteratorStreamer` from Transformers
- Threading separates model generation from UI updates
- Generator pattern enables token-by-token streaming to the interface

**Context Window Management**
- Automatic conversation history truncation based on configurable token limits
- Recent messages prioritized when context exceeds model capacity
- Template system provides structured prompts for different conversation types

**Quantization and Memory Optimization**
- 4-bit and 8-bit quantization support via BitsAndBytesConfig
- Automatic device detection and placement (GPU/CPU)
- Memory-efficient model loading with configurable precision

## Configuration Management

**Environment-Based Configuration**
- `config.py` provides centralized configuration with environment variable overrides
- Model-specific parameters defined in `MODEL_CONFIGS` dictionary
- Feature flags control optional functionality and experimental features

**Runtime Parameter Adjustment**
- Generation parameters (temperature, max_tokens) adjustable via UI sidebar
- Model switching supported through configuration updates
- Performance settings configurable for different hardware setups

## Important Implementation Details

**Model Loading Strategy**
- Lazy loading: models instantiated but not loaded until first use
- Automatic fallback to CPU if CUDA unavailable
- Support for private Hugging Face models via authentication tokens

**Error Handling and Logging**
- Comprehensive error handling with user-friendly messages
- System events, conversations, and feedback logged separately
- Session-based tracking for analytics and debugging

**Security Considerations**
- Input validation and pattern blocking configured in `SECURITY_CONFIG`
- Rate limiting support (configurable but disabled by default)
- No code execution capabilities enabled for safety

When working with this codebase, focus on the separation between UI logic (`app.py`), conversation orchestration (`chat_handler.py`), and model inference (`llama_model.py`). The modular design allows independent modification of each layer while maintaining clean interfaces between components.