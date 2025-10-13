import json
import time
from typing import List, Dict, Generator, Any
from data.templates import PromptTemplates
from data.mental_health_templates import MentalHealthTemplates
from data.mood_tracker import MoodTracker


class ChatHandler:
    """Handles chat flow, conversation context, and model inference coordination"""
    
    def __init__(self, max_context_length: int = 4000):
        self.max_context_length = max_context_length
        self.prompt_templates = PromptTemplates()
        self.mental_health_templates = MentalHealthTemplates()
        self.mood_tracker = MoodTracker()
        self.conversation_history = []
        self.mental_health_mode = True  # Enable mental health support by default
        
    def get_response(self, user_input: str, messages: List[Dict], model) -> Generator[str, None, None]:
        """
        Generate streaming response for user input
        
        Args:
            user_input: The user's message
            messages: Chat history from session state
            model: The loaded LLaMA model instance
            
        Yields:
            Response chunks as they are generated
        """
        try:
            # Prepare the conversation context
            context = self._prepare_context(user_input, messages)
            
            # Generate response using the model
            response_generator = model.generate_response(context)
            
            # Stream the response
            for chunk in response_generator:
                yield chunk
                
        except Exception as e:
            error_message = f"Error generating response: {str(e)}"
            yield error_message
    
    def _prepare_context(self, user_input: str, messages: List[Dict]) -> str:
        """
        Prepare conversation context for the model
        
        Args:
            user_input: Current user input
            messages: Previous messages in the conversation
            
        Returns:
            Formatted context string for the model
        """
        # Check for crisis keywords first
        if self.mental_health_mode and self.mental_health_templates.detect_crisis_keywords(user_input):
            system_prompt = self.mental_health_templates.get_system_prompt("crisis_support")
        elif self.mental_health_mode:
            system_prompt = self.mental_health_templates.get_system_prompt("mental_health_support")
        else:
            system_prompt = self.prompt_templates.get_system_prompt()
        
        # Format conversation history
        context_messages = []
        
        # Add system message
        context_messages.append(f"System: {system_prompt}")
        
        # Add recent conversation history (truncated to fit context window)
        recent_messages = self._truncate_context(messages)
        
        for msg in recent_messages:
            role = msg["role"].capitalize()
            content = msg["content"]
            context_messages.append(f"{role}: {content}")
        
        # Add current user input
        context_messages.append(f"User: {user_input}")
        context_messages.append("Assistant:")
        
        return "\n\n".join(context_messages)
    
    def _truncate_context(self, messages: List[Dict]) -> List[Dict]:
        """
        Truncate conversation history to fit within context window
        
        Args:
            messages: Full conversation history
            
        Returns:
            Truncated messages that fit within context length
        """
        if not messages:
            return []
        
        # Calculate approximate token count (rough estimation: 4 chars per token)
        total_length = 0
        truncated_messages = []
        
        # Go through messages in reverse order (most recent first)
        for message in reversed(messages):
            message_length = len(message["content"]) // 4  # Rough token estimation
            
            if total_length + message_length > self.max_context_length:
                break
                
            truncated_messages.insert(0, message)  # Insert at beginning to maintain order
            total_length += message_length
        
        return truncated_messages
    
    def process_user_feedback(self, message_id: str, feedback: Dict[str, Any]) -> bool:
        """
        Process user feedback for response improvement
        
        Args:
            message_id: Unique identifier for the message
            feedback: User feedback data (rating, comments, etc.)
            
        Returns:
            Success status of feedback processing
        """
        try:
            # Store feedback for future model improvements
            feedback_data = {
                "message_id": message_id,
                "timestamp": time.time(),
                "feedback": feedback
            }
            
            # In a real implementation, you might store this in a database
            # or use it for model fine-tuning
            self._store_feedback(feedback_data)
            
            return True
            
        except Exception as e:
            print(f"Error processing feedback: {e}")
            return False
    
    def _store_feedback(self, feedback_data: Dict[str, Any]) -> None:
        """
        Store feedback data for future use
        
        Args:
            feedback_data: Processed feedback information
        """
        # This could be enhanced to store in a database or file
        # For now, we'll just log it
        print(f"Feedback stored: {json.dumps(feedback_data, indent=2)}")
    
    def get_conversation_summary(self, messages: List[Dict]) -> str:
        """
        Generate a summary of the current conversation
        
        Args:
            messages: Conversation messages
            
        Returns:
            Summary of the conversation
        """
        if not messages:
            return "No conversation yet."
        
        # Create a simple summary based on message count and topics
        user_messages = [msg for msg in messages if msg["role"] == "user"]
        assistant_messages = [msg for msg in messages if msg["role"] == "assistant"]
        
        summary = f"Conversation with {len(user_messages)} user messages and {len(assistant_messages)} assistant responses."
        
        # Add first and last topics if available
        if user_messages:
            first_topic = user_messages[0]["content"][:50] + "..." if len(user_messages[0]["content"]) > 50 else user_messages[0]["content"]
            summary += f" Started with: '{first_topic}'"
            
            if len(user_messages) > 1:
                last_topic = user_messages[-1]["content"][:50] + "..." if len(user_messages[-1]["content"]) > 50 else user_messages[-1]["content"]
                summary += f" Latest: '{last_topic}'"
        
        return summary
    
    def clear_context(self) -> None:
        """Clear conversation context and history"""
        self.conversation_history = []
    
    def export_conversation(self, messages: List[Dict]) -> str:
        """
        Export conversation in a structured format
        
        Args:
            messages: Conversation messages to export
            
        Returns:
            JSON string of the conversation
        """
        export_data = {
            "timestamp": time.time(),
            "message_count": len(messages),
            "messages": messages,
            "summary": self.get_conversation_summary(messages)
        }
        
        return json.dumps(export_data, indent=2, ensure_ascii=False)
    
    def detect_crisis_situation(self, user_input: str) -> bool:
        """
        Detect if user input indicates a crisis situation
        
        Args:
            user_input: User's message to analyze
            
        Returns:
            True if crisis keywords detected
        """
        return self.mental_health_templates.detect_crisis_keywords(user_input)
    
    def get_crisis_response(self) -> str:
        """
        Get immediate crisis response with resources
        
        Returns:
            Crisis response template with resources
        """
        return self.mental_health_templates.get_crisis_response_template()
    
    def get_mood_checkin_prompt(self) -> str:
        """
        Get a mood check-in prompt for daily emotional assessment
        
        Returns:
            Random mood check-in prompt
        """
        return self.mental_health_templates.get_mood_checkin_prompt()
    
    def get_coping_strategies(self, emotion: str) -> List[str]:
        """
        Get coping strategies for specific emotions
        
        Args:
            emotion: Type of emotion (anxiety, depression, stress, etc.)
            
        Returns:
            List of relevant coping strategies
        """
        return self.mental_health_templates.get_coping_strategies(emotion)
    
    def toggle_mental_health_mode(self, enabled: bool = True) -> None:
        """
        Toggle mental health support mode
        
        Args:
            enabled: Whether to enable mental health features
        """
        self.mental_health_mode = enabled
    
    def record_mood_entry(self, session_id: str, mood_data: Dict) -> bool:
        """
        Record mood tracking entry
        
        Args:
            session_id: Current session identifier
            mood_data: Mood and wellness data
            
        Returns:
            Success status
        """
        return self.mood_tracker.record_mood_entry(session_id, mood_data)
    
    def get_mood_trends(self, session_id: str, days: int = 14) -> Dict:
        """
        Get mood trends analysis
        
        Args:
            session_id: Session identifier
            days: Number of days to analyze
            
        Returns:
            Trends analysis with recommendations
        """
        return self.mood_tracker.get_mood_trends(session_id, days)
