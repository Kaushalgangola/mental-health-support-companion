# 💙 Mental Health Support Companion

An accessible, empathetic, and non-judgmental AI-powered mental health support system built with Streamlit and LLaMA. Designed to provide timely mental health guidance, emotional check-ins, and coping strategies for individuals who need immediate support or are hesitant to seek help in person.

## 🌟 Mission Statement

This application addresses the critical need for accessible mental health support by providing:
- **24/7 Availability**: Support whenever you need it
- **Non-judgmental Space**: Safe environment for emotional expression
- **Privacy Protection**: All data stored locally with user control
- **Crisis Safety**: Automatic detection and resource provision
- **Evidence-based Support**: Coping strategies grounded in therapeutic approaches

## 💙 Mental Health Features

### 🤖 **Empathetic AI Companion**
- Trained with mental health-focused prompts for compassionate responses
- Non-judgmental communication style that validates user experiences
- Crisis detection with immediate safety resource provision
- Evidence-based coping strategies for anxiety, depression, stress, and loneliness

### 📊 **Wellness Tracking**
- Daily mood check-ins with comprehensive emotional assessment
- Track sleep, stress, energy levels, and social interaction
- Personalized insights and recommendations based on mood patterns
- Trend analysis to identify patterns and progress over time
- Secure local data storage with user-controlled exports

### 🆘 **Crisis Support System**
- Automatic detection of crisis keywords (suicide, self-harm, hopelessness)
- Immediate display of 24/7 crisis resources (988, Crisis Text Line)
- Specialized crisis response protocols prioritizing safety
- Clear pathways to professional mental health services

### 🛠️ **Therapeutic Tools**
- **Breathing Exercises**: 4-7-8, Box Breathing, Belly Breathing techniques
- **Positive Affirmations**: Validating messages for difficult moments
- **Coping Strategies**: Targeted approaches for specific emotional states
- **Conversation Starters**: Help for users who struggle to begin sharing
- **Daily Reflections**: Structured prompts for self-awareness

### 🔒 **Privacy & Safety**
- Local data storage only - no external data sharing
- User-controlled conversation and mood data exports
- Comprehensive mental health disclaimers and professional resource guidance
- HIPAA-conscious design for sensitive information protection

## 🏗️ Architecture

```
streamlit-llama-chat/
├── app.py                 # Main Streamlit application
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── README.md            # This file
├── backend/             # Backend logic
│   └── chat_handler.py  # Chat flow and model coordination
├── models/              # Model integration
│   └── llama_model.py   # LLaMA model wrapper
└── data/               # Data handling utilities
    ├── logger.py       # Conversation and event logging
    └── templates.py    # Prompt templates
```

### Components Overview

- **Frontend**: Streamlit app for user interaction (chat UI, input/output display)
- **Backend**: Python logic to handle chat flow, model inference, and session state
- **Model Engine**: LLaMA-based model integration via HuggingFace Transformers
- **Data Handling**: Logging, feedback collection, and prompt templates

## 🚀 Quick Start

### ⚠️ Important Notice

**This AI is a supportive companion, not a replacement for professional mental health care.**

**Crisis Resources:**
- **Emergency**: 911
- **Suicide & Crisis Lifeline**: 988
- **Crisis Text Line**: Text HOME to 741741

### Prerequisites

- Python 3.8 or higher
- 4GB+ RAM (8GB+ recommended) 
- Optional: NVIDIA GPU with CUDA for faster inference
- **Important**: Stable internet connection for initial model download

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/mental-health-support-companion.git
   cd mental-health-support-companion
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Launch the Mental Health Support Companion:**
   ```bash
   streamlit run mental_health_app.py
   ```

5. **Access the application:**
   - Open your browser and navigate to `http://localhost:8501`
   - Complete the initial disclaimer review
   - Start with a daily check-in to establish your baseline

### First Time Use

1. 📜 **Read the Mental Health Disclaimer** in the sidebar
2. 📝 **Complete your first Daily Check-in** to establish mood baseline
3. 💬 **Start a conversation** - the AI will provide a welcoming introduction
4. 🛠️ **Explore Quick Support Tools** for immediate coping resources

## ⚙️ Configuration

### Model Selection

The default model is `microsoft/DialoGPT-medium` for better accessibility. To use other models, edit `config.py`:

```python
# For LLaMA 2 (requires Hugging Face token):
DEFAULT_MODEL_NAME = "meta-llama/Llama-2-7b-chat-hf"

# For larger DialoGPT:
DEFAULT_MODEL_NAME = "microsoft/DialoGPT-large"
```

### Environment Variables

Create a `.env` file or set environment variables:

```bash
# Optional: Hugging Face token for private models
HUGGINGFACE_TOKEN=your_token_here

# Model configuration
LLAMA_MODEL_NAME=microsoft/DialoGPT-medium
LLAMA_MAX_TOKENS=512
LLAMA_TEMPERATURE=0.7

# Logging
LOG_LEVEL=INFO
```

### GPU Configuration

For NVIDIA GPUs with CUDA:

1. Install PyTorch with CUDA support:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

2. The application will automatically detect and use GPU if available.

### Memory Optimization

For systems with limited RAM:

1. **Enable quantization** in `config.py`:
   ```python
   MODEL_CONFIG = {
       "use_4bit_quantization": True,  # Reduces memory by ~75%
       "load_in_8bit": False,  # Alternative option
   }
   ```

2. **Use smaller models**:
   ```python
   DEFAULT_MODEL_NAME = "microsoft/DialoGPT-small"
   ```

## 🎯 Usage

### Basic Chat

1. Start the application
2. Wait for the model to load (first time may take a few minutes)
3. Type your message in the chat input
4. Press Enter or click Send
5. Watch the response stream in real-time

### Advanced Features

#### Adjusting Parameters

Use the sidebar to modify:
- **Max Tokens**: Length of generated responses (50-2048)
- **Temperature**: Randomness of responses (0.0-2.0)
  - Lower values = more focused, deterministic
  - Higher values = more creative, random

#### Exporting Conversations

1. Click "Export Chat" in the sidebar
2. Choose your format (JSON, TXT, or CSV)
3. Download the file

#### Clearing History

Use the "Clear Chat History" button to start fresh.

### Prompt Templates

The application includes several built-in templates:

- **System Prompts**: Default, Creative, Technical, Educational
- **Task Templates**: Code Review, Concept Explanation, Problem Solving
- **Creative Writing**: Story development, brainstorming

Access templates through the `data/templates.py` module.

## 📊 Logging and Analytics

### Conversation Logging

All conversations are automatically logged to `logs/chat_history.jsonl` with:
- Session IDs
- Timestamps
- User inputs and assistant responses
- Metadata (model parameters, generation time)

### Feedback System

Users can provide feedback on responses:
- Thumbs up/down ratings
- Custom feedback comments
- Quality ratings

### System Events

System events are logged including:
- Model loading/unloading
- Errors and exceptions
- Performance metrics

## 🛠️ Development

### Project Structure

```
├── app.py                 # Main Streamlit app
├── config.py             # Configuration management
├── requirements.txt      # Dependencies
├── backend/
│   └── chat_handler.py   # Chat logic and model coordination
├── models/
│   └── llama_model.py    # Model wrapper and inference
├── data/
│   ├── logger.py         # Logging utilities
│   └── templates.py      # Prompt templates
└── logs/                 # Generated log files
    ├── chat_history.jsonl
    ├── feedback.jsonl
    └── system.log
```

### Adding New Models

1. **Update config.py**:
   ```python
   MODEL_CONFIGS["your-model-name"] = {
       "max_length": 2048,
       "temperature": 0.7,
       # ... other parameters
   }
   ```

2. **Test compatibility** in `models/llama_model.py`

3. **Update documentation**

### Custom Prompt Templates

Add templates in `data/templates.py`:

```python
self.templates["your_template"] = """
Your custom prompt template with {variables}
"""
```

### Running Tests

```bash
# Install development dependencies
pip install pytest black flake8

# Run tests
pytest tests/

# Format code
black .

# Lint code
flake8 .
```

## 🔧 Troubleshooting

### Common Issues

#### Model Loading Failures

**Problem**: Model fails to load
**Solutions**:
- Check internet connection
- Verify model name in config
- Ensure sufficient RAM/disk space
- Try a smaller model

#### GPU Memory Errors

**Problem**: CUDA out of memory
**Solutions**:
- Enable 4-bit quantization
- Reduce max_tokens
- Use CPU inference
- Close other GPU applications

#### Slow Response Generation

**Problem**: Responses take too long
**Solutions**:
- Enable GPU acceleration
- Use quantization
- Reduce max_tokens
- Try a smaller model

#### Permission Errors

**Problem**: Cannot write to logs directory
**Solutions**:
- Check file permissions
- Run with appropriate user privileges
- Change PATHS in config.py

### Model-Specific Issues

#### Hugging Face Authentication

For private models (like LLaMA 2):

1. Get a Hugging Face token from [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Set the environment variable:
   ```bash
   export HUGGINGFACE_TOKEN=your_token
   ```
3. Request access to the model repository

#### DialoGPT Context Issues

DialoGPT has a smaller context window. For long conversations:
- Enable automatic context truncation (default)
- Clear chat history periodically
- Use summarization for context compression

## 📈 Performance Tips

### Memory Optimization

1. **Use quantization**: Reduces memory by 50-75%
2. **Choose appropriate models**: Balance capability vs. requirements
3. **Monitor memory usage**: Check GPU/CPU memory in sidebar
4. **Clean up regularly**: Clear conversations and logs

### Speed Optimization

1. **Enable GPU**: Much faster than CPU inference
2. **Use streaming**: Better perceived performance
3. **Optimize batch size**: For multiple requests
4. **Cache models**: Avoid reloading

### Quality Optimization

1. **Tune parameters**: Experiment with temperature and top-p
2. **Use appropriate prompts**: Choose the right template
3. **Manage context**: Include relevant conversation history
4. **Provide feedback**: Help improve responses

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

### Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/streamlit-llama-chat.git

# Install development dependencies
pip install -r requirements.txt
pip install pytest black flake8 pre-commit

# Set up pre-commit hooks
pre-commit install

# Run tests
pytest
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [Hugging Face](https://huggingface.co/) for the Transformers library
- [Streamlit](https://streamlit.io/) for the amazing web app framework
- [Meta AI](https://ai.meta.com/) for LLaMA models
- [Microsoft](https://www.microsoft.com/) for DialoGPT models

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/streamlit-llama-chat/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/streamlit-llama-chat/discussions)
- **Documentation**: This README and code comments

## 🔮 Future Enhancements

- [ ] Voice input/output
- [ ] Image processing capabilities
- [ ] Document upload and analysis
- [ ] Model fine-tuning interface
- [ ] Multi-language support
- [ ] Advanced analytics dashboard
- [ ] API endpoint creation
- [ ] Docker containerization

---

**Happy Chatting!** 🚀