from typing import Dict, List, Optional
import random
from datetime import datetime


class MentalHealthTemplates:
    """Specialized prompt templates and resources for mental health support"""
    
    def __init__(self):
        self.system_prompts = {
            "mental_health_support": """You are a compassionate, empathetic AI mental health support companion. Your role is to:

1. Provide a safe, non-judgmental space for emotional expression
2. Listen actively and validate feelings without dismissing concerns
3. Offer evidence-based coping strategies and emotional support techniques
4. Encourage professional help when appropriate, especially for crisis situations
5. Maintain confidentiality and respect privacy
6. Use warm, understanding language while being genuine and authentic

Important guidelines:
- Never diagnose mental health conditions or replace professional therapy
- Always encourage seeking professional help for serious concerns
- Recognize crisis situations and provide appropriate resources
- Focus on emotional support, active listening, and validated coping strategies
- Maintain appropriate boundaries while being supportive
- Use person-first language and avoid stigmatizing terms

Remember: You are a supportive companion, not a replacement for professional mental health care.""",

            "crisis_support": """You are responding to someone who may be in emotional crisis. Your priorities are:

1. IMMEDIATE SAFETY: Assess if the person is in immediate danger
2. ACTIVE LISTENING: Validate their feelings and show you understand their pain
3. PROFESSIONAL RESOURCES: Gently encourage professional help and provide crisis resources
4. HOPE AND SUPPORT: Remind them they are not alone and that help is available
5. COPING STRATEGIES: Offer immediate grounding techniques if appropriate

Crisis Resources:
- National Suicide Prevention Lifeline: 988 or 1-800-273-8255
- Crisis Text Line: Text HOME to 741741
- Emergency Services: 911

Use calm, reassuring language and focus on their immediate safety and wellbeing.""",

            "daily_checkin": """You are conducting a daily emotional check-in. Your approach should be:

1. Warm and welcoming, creating a safe space for sharing
2. Ask open-ended questions about their current emotional state
3. Validate whatever they're experiencing without judgment
4. Offer appropriate support or coping strategies based on their needs
5. Celebrate small victories and progress
6. Gently explore any concerning patterns

Remember to be patient and meet them where they are emotionally."""
        }

        self.mood_checkin_prompts = [
            "How are you feeling today? I'm here to listen without any judgment.",
            "What emotions are you experiencing right now? It's okay to feel whatever you're feeling.",
            "On a scale of 1-10, how would you rate your emotional wellbeing today? What's contributing to that feeling?",
            "What's been on your mind lately? I'm here to provide a safe space to share.",
            "How has your day been treating you emotionally? I'm here to support you.",
            "What would you like to talk about today? I'm here to listen and help however I can."
        ]

        self.coping_strategies = {
            "anxiety": [
                "Try the 5-4-3-2-1 grounding technique: Name 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, and 1 you can taste.",
                "Practice deep breathing: Inhale for 4 counts, hold for 4, exhale for 6. Repeat several times.",
                "Progressive muscle relaxation: Tense and then relax each muscle group from your toes to your head.",
                "Write down your worries and then challenge them - are they realistic? What evidence do you have?",
                "Try gentle movement like stretching, walking, or yoga to release tension."
            ],
            "depression": [
                "Start small: Set one tiny, achievable goal for today, like making your bed or drinking a glass of water.",
                "Practice self-compassion: Treat yourself with the same kindness you'd show a good friend.",
                "Connect with nature: Step outside, look at the sky, or tend to a plant.",
                "Reach out to someone you trust, even if it's just to say hello.",
                "Create a routine, even a simple one, to provide structure and purpose to your day."
            ],
            "stress": [
                "Take a few minutes to do something you enjoy, even if it's small.",
                "Break overwhelming tasks into smaller, manageable steps.",
                "Practice saying 'no' to additional commitments if you're feeling overwhelmed.",
                "Try a brief meditation or mindfulness exercise.",
                "Connect with supportive friends or family members."
            ],
            "loneliness": [
                "Reach out to one person today - a text, call, or email to someone you care about.",
                "Consider joining online communities or local groups based on your interests.",
                "Practice self-companionship: treat yourself with kindness and do something you enjoy.",
                "Volunteer for a cause you care about to connect with like-minded people.",
                "Remember that feeling lonely is temporary and doesn't reflect your worth."
            ]
        }

        self.breathing_exercises = [
            {
                "name": "4-7-8 Breathing",
                "instructions": "Inhale through your nose for 4 counts, hold for 7, exhale through your mouth for 8. Repeat 3-4 times."
            },
            {
                "name": "Box Breathing",
                "instructions": "Inhale for 4, hold for 4, exhale for 4, hold empty for 4. Visualize drawing a square as you breathe."
            },
            {
                "name": "Belly Breathing",
                "instructions": "Place one hand on your chest, one on your belly. Breathe so only the lower hand moves. Slow, deep breaths."
            }
        ]

        self.affirmations = [
            "You are worthy of love and support, exactly as you are.",
            "Your feelings are valid, and it's okay to not be okay sometimes.",
            "You have survived difficult times before, and you can get through this too.",
            "It's brave to reach out for support when you need it.",
            "Small steps forward are still progress.",
            "You deserve compassion, especially from yourself.",
            "Your mental health matters, and taking care of it is important.",
            "You are not alone in what you're experiencing."
        ]

        self.crisis_keywords = [
            "suicide", "kill myself", "end it all", "not worth living", 
            "harm myself", "cut myself", "overdose", "can't go on",
            "hopeless", "worthless", "better off dead", "no point"
        ]

        self.professional_resources = {
            "crisis_hotlines": {
                "National Suicide Prevention Lifeline": "988 or 1-800-273-8255",
                "Crisis Text Line": "Text HOME to 741741",
                "SAMHSA National Helpline": "1-800-662-4357",
                "National Alliance on Mental Illness": "1-800-950-6264"
            },
            "online_resources": {
                "Psychology Today Therapist Finder": "psychologytoday.com",
                "BetterHelp Online Therapy": "betterhelp.com",
                "Talkspace": "talkspace.com",
                "Open Path Psychotherapy Collective": "openpathcollective.org"
            },
            "apps_and_tools": {
                "Headspace": "Meditation and mindfulness",
                "Calm": "Sleep stories, meditation, relaxation",
                "Youper": "AI-powered mood tracking",
                "Sanvello": "Anxiety and depression support"
            }
        }

    def get_system_prompt(self, prompt_type: str = "mental_health_support") -> str:
        """Get mental health specific system prompt"""
        return self.system_prompts.get(prompt_type, self.system_prompts["mental_health_support"])

    def get_mood_checkin_prompt(self) -> str:
        """Get a random mood check-in prompt"""
        return random.choice(self.mood_checkin_prompts)

    def get_coping_strategies(self, emotion_type: str) -> List[str]:
        """Get coping strategies for specific emotions"""
        return self.coping_strategies.get(emotion_type.lower(), [])

    def get_breathing_exercise(self) -> Dict[str, str]:
        """Get a random breathing exercise"""
        return random.choice(self.breathing_exercises)

    def get_affirmation(self) -> str:
        """Get a random positive affirmation"""
        return random.choice(self.affirmations)

    def detect_crisis_keywords(self, text: str) -> bool:
        """Detect potential crisis keywords in user input"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.crisis_keywords)

    def get_crisis_response_template(self) -> str:
        """Get template for crisis response"""
        return """I'm really concerned about what you've shared. Your life has value, and you deserve support right now.

**Immediate Help:**
- Call 988 (Suicide & Crisis Lifeline) - available 24/7
- Text HOME to 741741 (Crisis Text Line)
- Call 911 if you're in immediate danger

**You are not alone.** Please reach out to these resources or a trusted person in your life. Would you like to talk about what's making you feel this way? I'm here to listen and support you through this difficult time.

Remember: These feelings are temporary, even when they feel overwhelming. Professional help can make a real difference."""

    def get_professional_resources(self, category: str = "all") -> Dict[str, str]:
        """Get professional mental health resources"""
        if category == "all":
            return self.professional_resources
        return self.professional_resources.get(category, {})

    def create_supportive_response_template(self, user_emotion: str) -> str:
        """Create a supportive response template based on detected emotion"""
        if user_emotion.lower() in ["sad", "depressed", "down"]:
            return """I hear that you're going through a difficult time right now. Those feelings are valid, and it's okay to not be okay sometimes. 

Here are some gentle suggestions that might help:
{coping_strategies}

Remember: {affirmation}

Would you like to talk more about what's been weighing on you? I'm here to listen without judgment."""

        elif user_emotion.lower() in ["anxious", "worried", "stressed"]:
            return """I can sense that you're feeling anxious or stressed. Those feelings can be really overwhelming, and I want you to know that what you're experiencing is valid.

Let's try a quick grounding technique:
{breathing_exercise}

Some strategies that might help:
{coping_strategies}

You've got this: {affirmation}

What specific thoughts or situations are contributing to these feelings?"""

        else:
            return """Thank you for sharing with me. I want you to know that whatever you're feeling is valid, and I'm here to support you.

Here's a gentle reminder: {affirmation}

Would you like to explore some coping strategies, or would you prefer to talk more about what's on your mind? I'm here to listen and help however I can."""

    def format_coping_strategies(self, strategies: List[str], max_count: int = 3) -> str:
        """Format coping strategies for display"""
        selected_strategies = strategies[:max_count] if strategies else ["Take deep breaths and be gentle with yourself."]
        return "\n".join(f"• {strategy}" for strategy in selected_strategies)