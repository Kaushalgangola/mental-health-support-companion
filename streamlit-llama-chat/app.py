import streamlit as st
from backend.chat_handler import ChatHandler
from models.llama_model import LlamaModel
from data.logger import ChatLogger
import config

def initialize_session_state():
    """Initialize session state variables"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chat_handler" not in st.session_state:
        st.session_state.chat_handler = ChatHandler()
    if "model" not in st.session_state:
        st.session_state.model = LlamaModel()
    if "logger" not in st.session_state:
        st.session_state.logger = ChatLogger()

def display_chat_messages():
    """Display chat messages from session state"""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def handle_user_input():
    """Handle user input and generate response"""
    if prompt := st.chat_input("What would you like to know?"):
        # Add user message to session state
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate and display assistant response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Get response from chat handler
            response_generator = st.session_state.chat_handler.get_response(
                prompt, 
                st.session_state.messages,
                st.session_state.model
            )
            
            # Stream the response
            for response_chunk in response_generator:
                full_response += response_chunk
                message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
        
        # Add assistant response to session state
        st.session_state.messages.append({"role": "assistant", "content": full_response})
        
        # Log the conversation
        st.session_state.logger.log_conversation(prompt, full_response)

def main():
    """Main application function"""
    st.set_page_config(
        page_title="LLaMA Chat Assistant",
        page_icon="🦙",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🦙 LLaMA Chat Assistant")
    st.markdown("---")
    
    # Initialize session state
    initialize_session_state()
    
    # Sidebar configuration
    with st.sidebar:
        st.header("Configuration")
        
        # Model settings
        st.subheader("Model Settings")
        max_tokens = st.slider("Max Tokens", 50, 2048, config.DEFAULT_MAX_TOKENS)
        temperature = st.slider("Temperature", 0.0, 2.0, config.DEFAULT_TEMPERATURE, 0.1)
        
        # Update model parameters
        st.session_state.model.update_parameters(
            max_tokens=max_tokens,
            temperature=temperature
        )
        
        # Chat controls
        st.subheader("Chat Controls")
        if st.button("Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
        
        if st.button("Export Chat"):
            chat_export = st.session_state.logger.export_chat_history()
            st.download_button(
                label="Download Chat History",
                data=chat_export,
                file_name="chat_history.json",
                mime="application/json"
            )
        
        # Model status
        st.subheader("Model Status")
        model_status = st.session_state.model.get_status()
        if model_status["loaded"]:
            st.success(f"✅ Model loaded: {model_status['model_name']}")
        else:
            st.error("❌ Model not loaded")
            if st.button("Load Model"):
                with st.spinner("Loading model..."):
                    st.session_state.model.load_model()
                st.rerun()
    
    # Main chat interface
    display_chat_messages()
    handle_user_input()
    
    # Footer
    st.markdown("---")
    st.markdown("Built with Streamlit and LLaMA 🚀")

if __name__ == "__main__":
    main()