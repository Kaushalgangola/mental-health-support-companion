import streamlit as st
from backend.chat_handler import ChatHandler
from models.llama_model import LlamaModel
from data.logger import ChatLogger
from data.mental_health_templates import MentalHealthTemplates
from data.mood_tracker import MoodTracker
import config
import json
from datetime import datetime
import uuid

def initialize_session_state():
    """Initialize session state variables for mental health app"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "chat_handler" not in st.session_state:
        st.session_state.chat_handler = ChatHandler()
    if "model" not in st.session_state:
        st.session_state.model = LlamaModel()
    if "logger" not in st.session_state:
        st.session_state.logger = ChatLogger()
    if "mood_tracker" not in st.session_state:
        st.session_state.mood_tracker = MoodTracker()
    if "mental_health_templates" not in st.session_state:
        st.session_state.mental_health_templates = MentalHealthTemplates()
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())
    if "show_mood_checkin" not in st.session_state:
        st.session_state.show_mood_checkin = False
    if "crisis_mode" not in st.session_state:
        st.session_state.crisis_mode = False

def show_disclaimer():
    """Display mental health disclaimer and important information"""
    with st.sidebar:
        st.markdown("### ⚠️ Important Notice")
        with st.expander("Mental Health Disclaimer", expanded=False):
            st.markdown("""
            **This AI is a supportive companion, not a replacement for professional mental health care.**
            
            **🆘 Crisis Resources:**
            - **988** - Suicide & Crisis Lifeline
            - **911** - Emergency Services
            - **Text HOME to 741741** - Crisis Text Line
            
            **When to Seek Professional Help:**
            - Persistent feelings of sadness or hopelessness
            - Thoughts of self-harm or suicide
            - Significant changes in sleep, appetite, or behavior
            - Difficulty functioning in daily life
            - Substance abuse concerns
            
            **Find Professional Help:**
            - [Psychology Today](https://psychologytoday.com)
            - [BetterHelp](https://betterhelp.com)
            - Your healthcare provider
            - Local mental health services
            
            **Your Privacy:** Conversations are logged locally for your benefit and can be exported. No data is shared externally.
            """)

def display_mood_trends():
    """Display mood tracking trends and insights"""
    st.subheader("📊 Your Mood Insights")
    
    trends = st.session_state.mood_tracker.get_mood_trends(st.session_state.session_id, days=30)
    
    if "error" in trends:
        st.info("Start tracking your mood to see personalized insights and trends over time.")
        return
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        mood_analysis = trends.get("mood_analysis", {})
        avg_mood = mood_analysis.get("average_mood", "N/A")
        st.metric("Average Mood", f"{avg_mood}/7" if avg_mood != "N/A" else "N/A")
    
    with col2:
        total_entries = trends.get("total_entries", 0)
        st.metric("Check-ins", total_entries)
    
    with col3:
        recent_trend = mood_analysis.get("recent_trend", "N/A")
        st.metric("Recent Trend", recent_trend)
    
    # Show recommendations
    recommendations = trends.get("recommendations", [])
    if recommendations:
        st.markdown("**💡 Personalized Recommendations:**")
        for rec in recommendations[:3]:  # Show top 3
            st.markdown(f"• {rec}")

def show_mood_checkin():
    """Display mood check-in interface"""
    st.subheader("🌟 Daily Check-in")
    
    questions = st.session_state.mood_tracker.create_check_in_questions()
    mood_data = {}
    
    with st.form("mood_checkin_form"):
        st.markdown("Take a moment to reflect on your current emotional state:")
        
        # Mood score
        mood_data["mood_score"] = st.slider(
            questions["mood_score"]["question"],
            min_value=1, max_value=7, value=4,
            help="1 = Very Low, 7 = Very Good"
        )
        
        # Emotions
        mood_data["emotions"] = st.multiselect(
            questions["emotions"]["question"],
            options=questions["emotions"]["options"],
            help="Select all emotions you're currently experiencing"
        )
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Sleep hours
            mood_data["sleep_hours"] = st.number_input(
                questions["sleep_hours"]["question"],
                min_value=0.0, max_value=12.0, value=7.0, step=0.5
            )
            
            # Stress level
            mood_data["stress_level"] = st.slider(
                questions["stress_level"]["question"],
                min_value=1, max_value=7, value=4
            )
        
        with col2:
            # Energy level
            mood_data["energy_level"] = st.slider(
                questions["energy_level"]["question"],
                min_value=1, max_value=7, value=4
            )
            
            # Social interaction
            mood_data["social_interaction"] = st.slider(
                questions["social_interaction"]["question"],
                min_value=1, max_value=7, value=4
            )
        
        # Notes
        mood_data["notes"] = st.text_area(
            questions["notes"]["question"],
            help="Optional: Share anything specific about your day"
        )
        
        submitted = st.form_submit_button("💾 Save Check-in")
        
        if submitted:
            success = st.session_state.mood_tracker.record_mood_entry(
                st.session_state.session_id, mood_data
            )
            if success:
                st.success("✅ Check-in saved! Thank you for taking time to reflect.")
                st.session_state.show_mood_checkin = False
                st.rerun()
            else:
                st.error("❌ There was an issue saving your check-in. Please try again.")

def display_crisis_alert():
    """Display crisis support information prominently"""
    st.error("🆘 **Crisis Support Available**")
    st.markdown("""
    **If you're in immediate danger, please call 911.**
    
    **24/7 Crisis Support:**
    - 📞 **988** - Suicide & Crisis Lifeline
    - 💬 **Text HOME to 741741** - Crisis Text Line
    - 🌐 **SAMHSA Helpline: 1-800-662-4357**
    
    You are not alone. Help is available.
    """)

def display_chat_messages():
    """Display chat messages with crisis detection"""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

def handle_user_input():
    """Handle user input with mental health focus and crisis detection"""
    if prompt := st.chat_input("Share what's on your mind... I'm here to listen and support you 💙"):
        # Crisis detection
               
        if st.session_state.chat_handler.detect_crisis_situation(prompt):
            st.session_state.crisis_mode = True
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.messages.append({"role": "assistant",
                "content": st.session_state.chat_handler.get_crisis_response()})
            st.rerun()
        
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
    """Main mental health support application"""
    st.set_page_config(
        page_title="💙 Mental Health Support Companion",
        page_icon="💙",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for mental health theme
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stAlert > div {
        border-radius: 10px;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main header
    st.markdown("""
    <div class="main-header">
        <h1>💙 Mental Health Support Companion</h1>
        <p>A safe, non-judgmental space for emotional support and wellness</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    initialize_session_state()
    
    # Crisis mode alert
    if st.session_state.crisis_mode:
        display_crisis_alert()
    
    # Sidebar configuration
    with st.sidebar:
        st.header("🌟 Wellness Dashboard")
        
        # Show disclaimer
        show_disclaimer()
        
        st.markdown("---")
        
        # Mood check-in button
        if st.button("📝 Daily Check-in"):
            st.session_state.show_mood_checkin = True
        
        # Mood trends
        display_mood_trends()
        
        st.markdown("---")
        
        # Conversation starters
        st.subheader("💭 Need Help Starting?")
        conversation_starters = [
            "I'm feeling overwhelmed today...",
            "I've been having trouble sleeping...",
            "I'm worried about something...",
            "I'm feeling lonely lately...",
            "I'm dealing with a lot of stress...",
            "I'm not sure how I'm feeling..."
        ]
        
        selected_starter = st.selectbox(
            "Choose a conversation starter:",
            [""] + conversation_starters,
            key="conversation_starter"
        )
        
        if selected_starter and st.button("💬 Start with this"):
            st.session_state.messages.append({"role": "user", "content": selected_starter})
            st.rerun()
        
        st.markdown("---")
        
        # Quick support tools
        st.subheader("🛠️ Quick Support Tools")
        
        if st.button("🫁 Breathing Exercise"):
            breathing = st.session_state.mental_health_templates.get_breathing_exercise()
            st.info(f"**{breathing['name']}**\n\n{breathing['instructions']}")
        
        if st.button("✨ Positive Affirmation"):
            affirmation = st.session_state.mental_health_templates.get_affirmation()
            st.success(f"💫 {affirmation}")
        
        if st.button("💡 Coping Strategy"):
            emotion = st.selectbox("For which emotion?", 
                                 ["anxiety", "depression", "stress", "loneliness"],
                                 key="coping_emotion")
            strategies = st.session_state.mental_health_templates.get_coping_strategies(emotion)
            if strategies:
                st.info(f"**Coping strategy for {emotion}:**\n\n• {strategies[0]}")
        
        st.markdown("---")
        
        # Chat controls
        st.subheader("💬 Chat Controls")
        if st.button("🔄 New Conversation"):
            st.session_state.messages = []
            st.session_state.crisis_mode = False
            st.rerun()
        
        if st.button("📊 Export My Data"):
            mood_export = st.session_state.mood_tracker.export_mood_data(st.session_state.session_id)
            st.download_button(
                label="📥 Download Mood Data",
                data=mood_export,
                file_name=f"mood_data_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json"
            )
        
        # Model status
        st.subheader("🤖 Support System Status")
        model_status = st.session_state.model.get_status()
        if model_status["loaded"]:
            st.success(f"✅ AI Support Active")
        else:
            st.error("❌ AI Support Loading...")
            if st.button("🔄 Initialize Support System"):
                with st.spinner("Loading AI support system..."):
                    st.session_state.model.load_model()
                st.rerun()
    
    # Main content area
    if st.session_state.show_mood_checkin:
        show_mood_checkin()
    else:
        # Welcome message for new users
        if not st.session_state.messages:
            welcome_msg = """
            Hello! I'm your mental health support companion. I'm here to provide a safe, non-judgmental space where you can:
            
            💙 **Express your feelings** without worry
            🌱 **Explore coping strategies** for difficult emotions
            📊 **Track your mood** and emotional patterns over time
            🆘 **Access crisis resources** when you need immediate help
            ✨ **Practice self-care** with guided exercises
            
            Please remember: I'm here to support you, but I cannot replace professional mental health care. If you're in crisis or need ongoing support, please reach out to a mental health professional.
            
            What would you like to talk about today? I'm here to listen. 💙
            """
            st.session_state.messages.append({"role": "assistant", "content": welcome_msg})
        
        # Display chat interface
        display_chat_messages()
        handle_user_input()
    
    # Footer with additional resources
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>💙 Remember: You matter, your feelings are valid, and help is always available. 💙</p>
        <p><small>Crisis Support: 988 | Text HOME to 741741 | Emergency: 911</small></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
