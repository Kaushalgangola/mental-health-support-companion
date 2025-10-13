from typing import Dict, List, Optional
import json
from datetime import datetime


class PromptTemplates:
    """Collection of prompt templates for different conversation scenarios"""
    
    def __init__(self):
        self.templates = {
            "system_default": """You are a helpful, knowledgeable, and friendly AI assistant. You provide accurate, informative, and well-structured responses to user queries. You maintain a professional yet conversational tone and always strive to be helpful while being honest about your limitations.""",
            
            "system_creative": """You are a creative and imaginative AI assistant. You excel at helping with creative writing, brainstorming, storytelling, and artistic endeavors. You think outside the box and provide unique perspectives while maintaining helpfulness and accuracy.""",
            
            "system_technical": """You are a technical AI assistant specializing in programming, technology, and engineering topics. You provide detailed, accurate technical information with code examples when appropriate. You break down complex concepts into understandable explanations.""",
            
            "system_educational": """You are an educational AI assistant focused on teaching and learning. You explain concepts clearly, provide examples, and help users understand topics step by step. You encourage questions and create a supportive learning environment.""",
            
            "code_review": """Please review the following code and provide feedback on:
1. Code quality and structure
2. Potential bugs or issues
3. Performance considerations
4. Best practices and improvements
5. Security considerations if applicable

Code:
{code}""",
            
            "explain_concept": """Please explain the concept of "{concept}" in a clear and understandable way. Include:
1. A simple definition
2. Key characteristics or components
3. Real-world examples or applications
4. Why it's important or useful
5. Any common misconceptions""",
            
            "problem_solving": """Help me solve this problem step by step:

Problem: {problem}

Please provide:
1. Analysis of the problem
2. Possible approaches or solutions
3. Step-by-step solution process
4. Explanation of the reasoning
5. Alternative approaches if applicable""",
            
            "creative_writing": """Help me with creative writing for the following:

Topic/Theme: {topic}
Style/Genre: {style}
Requirements: {requirements}

Please provide creative ideas, suggestions, or help develop the content based on these parameters.""",
            
            "summarization": """Please summarize the following text, highlighting the key points and main ideas:

Text to summarize:
{text}

Provide a concise summary that captures the essential information while maintaining clarity and accuracy."""
        }
        
        self.conversation_starters = [
            "Hello! I'm here to help you with any questions or tasks you have. What would you like to discuss today?",
            "Hi there! I'm ready to assist you. What can I help you with?",
            "Welcome! I'm an AI assistant here to help. What would you like to know or work on?",
            "Greetings! I'm here to provide information, answer questions, or help with various tasks. How can I assist you today?"
        ]
        
    def get_system_prompt(self, prompt_type: str = "default") -> str:
        """
        Get system prompt for conversation initialization
        
        Args:
            prompt_type: Type of system prompt (default, creative, technical, educational)
            
        Returns:
            System prompt string
        """
        key = f"system_{prompt_type}"
        return self.templates.get(key, self.templates["system_default"])
    
    def get_template(self, template_name: str, **kwargs) -> str:
        """
        Get a template with optional variable substitution
        
        Args:
            template_name: Name of the template
            **kwargs: Variables to substitute in the template
            
        Returns:
            Formatted template string
        """
        template = self.templates.get(template_name, "")
        
        if not template:
            return f"Template '{template_name}' not found."
        
        try:
            return template.format(**kwargs)
        except KeyError as e:
            return f"Template variable {e} not provided for template '{template_name}'."
    
    def create_conversation_prompt(self, user_input: str, context: str = "", 
                                 system_type: str = "default") -> str:
        """
        Create a complete conversation prompt
        
        Args:
            user_input: User's message
            context: Previous conversation context
            system_type: Type of system prompt to use
            
        Returns:
            Complete conversation prompt
        """
        system_prompt = self.get_system_prompt(system_type)
        
        if context:
            return f"{system_prompt}\n\nPrevious conversation context:\n{context}\n\nUser: {user_input}\nAssistant:"
        else:
            return f"{system_prompt}\n\nUser: {user_input}\nAssistant:"
    
    def format_chat_history(self, messages: List[Dict[str, str]], 
                           max_length: int = 2000) -> str:
        """
        Format chat history for use in prompts
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            max_length: Maximum character length for the formatted history
            
        Returns:
            Formatted chat history string
        """
        formatted_messages = []
        total_length = 0
        
        # Process messages in reverse order to prioritize recent messages
        for message in reversed(messages):
            role = message.get("role", "unknown").capitalize()
            content = message.get("content", "")
            
            formatted_msg = f"{role}: {content}"
            
            # Check if adding this message would exceed the limit
            if total_length + len(formatted_msg) > max_length:
                break
            
            formatted_messages.insert(0, formatted_msg)
            total_length += len(formatted_msg)
        
        return "\n\n".join(formatted_messages)
    
    def get_conversation_starter(self, index: int = 0) -> str:
        """
        Get a conversation starter message
        
        Args:
            index: Index of the starter message (defaults to 0, -1 for random)
            
        Returns:
            Conversation starter string
        """
        if index == -1:
            import random
            return random.choice(self.conversation_starters)
        
        if 0 <= index < len(self.conversation_starters):
            return self.conversation_starters[index]
        
        return self.conversation_starters[0]
    
    def create_task_specific_prompt(self, task_type: str, **kwargs) -> str:
        """
        Create a prompt for specific tasks
        
        Args:
            task_type: Type of task (code_review, explain_concept, etc.)
            **kwargs: Task-specific parameters
            
        Returns:
            Task-specific prompt
        """
        return self.get_template(task_type, **kwargs)
    
    def add_custom_template(self, name: str, template: str) -> bool:
        """
        Add a custom template
        
        Args:
            name: Template name
            template: Template content
            
        Returns:
            Success status
        """
        try:
            self.templates[name] = template
            return True
        except Exception:
            return False
    
    def list_templates(self) -> List[str]:
        """
        Get list of available template names
        
        Returns:
            List of template names
        """
        return list(self.templates.keys())
    
    def export_templates(self, file_path: str = None) -> str:
        """
        Export templates to JSON format
        
        Args:
            file_path: Optional file path to save templates
            
        Returns:
            JSON string of templates
        """
        export_data = {
            "templates": self.templates,
            "conversation_starters": self.conversation_starters,
            "export_timestamp": datetime.now().isoformat()
        }
        
        json_data = json.dumps(export_data, indent=2, ensure_ascii=False)
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(json_data)
            except Exception as e:
                print(f"Error saving templates to file: {e}")
        
        return json_data
    
    def import_templates(self, file_path: str) -> bool:
        """
        Import templates from JSON file
        
        Args:
            file_path: Path to JSON file containing templates
            
        Returns:
            Success status
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if "templates" in data:
                self.templates.update(data["templates"])
            
            if "conversation_starters" in data:
                self.conversation_starters.extend(data["conversation_starters"])
                # Remove duplicates while preserving order
                self.conversation_starters = list(dict.fromkeys(self.conversation_starters))
            
            return True
            
        except Exception as e:
            print(f"Error importing templates: {e}")
            return False
    
    def get_help_text(self) -> str:
        """
        Get help text explaining available templates and usage
        
        Returns:
            Help text string
        """
        help_text = """
Available Prompt Templates:

System Prompts:
- default: General helpful assistant
- creative: Creative and imaginative assistant
- technical: Technical/programming assistant
- educational: Teaching-focused assistant

Task Templates:
- code_review: Review code quality and suggest improvements
- explain_concept: Explain concepts clearly with examples
- problem_solving: Step-by-step problem solving approach
- creative_writing: Assist with creative writing tasks
- summarization: Summarize text and highlight key points

Usage:
- Use get_system_prompt(type) for system prompts
- Use get_template(name, **params) for task templates
- Use create_conversation_prompt() for complete prompts
- Use create_task_specific_prompt() for specific tasks

Custom templates can be added with add_custom_template().
"""
        return help_text.strip()