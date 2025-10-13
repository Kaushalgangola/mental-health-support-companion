import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import statistics


class MoodTracker:
    """Mood tracking and emotional check-in system for mental health support"""
    
    def __init__(self, db_path: str = "data/mood_tracking.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._init_database()
        
        self.mood_scale = {
            1: "Very Low",
            2: "Low", 
            3: "Somewhat Low",
            4: "Neutral",
            5: "Somewhat Good",
            6: "Good",
            7: "Very Good"
        }
        
        self.emotion_categories = [
            "happy", "sad", "angry", "anxious", "calm", "excited", 
            "frustrated", "hopeful", "lonely", "grateful", "stressed", 
            "peaceful", "overwhelmed", "content", "worried", "energetic"
        ]
        
    def _init_database(self):
        """Initialize SQLite database for mood tracking"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS mood_entries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    mood_score INTEGER,
                    emotions TEXT,
                    notes TEXT,
                    sleep_hours REAL,
                    stress_level INTEGER,
                    energy_level INTEGER,
                    social_interaction INTEGER,
                    physical_activity INTEGER,
                    medication_taken BOOLEAN,
                    therapy_session BOOLEAN
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS daily_reflections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    date DATE,
                    gratitude TEXT,
                    accomplishments TEXT,
                    challenges TEXT,
                    tomorrow_goals TEXT,
                    overall_reflection TEXT
                )
            """)
            
    def record_mood_entry(self, session_id: str, mood_data: Dict) -> bool:
        """Record a new mood entry"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO mood_entries 
                    (session_id, mood_score, emotions, notes, sleep_hours, 
                     stress_level, energy_level, social_interaction, 
                     physical_activity, medication_taken, therapy_session)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_id,
                    mood_data.get('mood_score'),
                    json.dumps(mood_data.get('emotions', [])),
                    mood_data.get('notes', ''),
                    mood_data.get('sleep_hours'),
                    mood_data.get('stress_level'),
                    mood_data.get('energy_level'),
                    mood_data.get('social_interaction'),
                    mood_data.get('physical_activity'),
                    mood_data.get('medication_taken', False),
                    mood_data.get('therapy_session', False)
                ))
            return True
        except Exception as e:
            print(f"Error recording mood entry: {e}")
            return False
    
    def get_mood_history(self, session_id: str, days: int = 30) -> List[Dict]:
        """Get mood history for the past specified days"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.execute("""
                    SELECT * FROM mood_entries 
                    WHERE session_id = ? AND timestamp >= datetime('now', '-{} days')
                    ORDER BY timestamp DESC
                """.format(days), (session_id,))
                
                entries = []
                for row in cursor.fetchall():
                    entry = dict(row)
                    entry['emotions'] = json.loads(entry['emotions']) if entry['emotions'] else []
                    entries.append(entry)
                
                return entries
        except Exception as e:
            print(f"Error retrieving mood history: {e}")
            return []
    
    def get_mood_trends(self, session_id: str, days: int = 14) -> Dict:
        """Analyze mood trends over specified time period"""
        entries = self.get_mood_history(session_id, days)
        
        if not entries:
            return {"error": "No mood data available"}
        
        mood_scores = [entry['mood_score'] for entry in entries if entry['mood_score']]
        stress_levels = [entry['stress_level'] for entry in entries if entry['stress_level']]
        energy_levels = [entry['energy_level'] for entry in entries if entry['energy_level']]
        
        trends = {
            "total_entries": len(entries),
            "date_range": f"{days} days",
            "mood_analysis": {},
            "patterns": {},
            "recommendations": []
        }
        
        if mood_scores:
            trends["mood_analysis"] = {
                "average_mood": round(statistics.mean(mood_scores), 1),
                "mood_range": f"{min(mood_scores)} - {max(mood_scores)}",
                "recent_trend": self._calculate_trend(mood_scores[-7:]) if len(mood_scores) >= 7 else "Insufficient data"
            }
        
        if stress_levels:
            avg_stress = statistics.mean(stress_levels)
            trends["patterns"]["stress"] = {
                "average": round(avg_stress, 1),
                "trend": "High" if avg_stress > 6 else "Moderate" if avg_stress > 4 else "Low"
            }
        
        if energy_levels:
            avg_energy = statistics.mean(energy_levels)
            trends["patterns"]["energy"] = {
                "average": round(avg_energy, 1),
                "trend": "High" if avg_energy > 6 else "Moderate" if avg_energy > 4 else "Low"
            }
        
        # Generate recommendations based on patterns
        trends["recommendations"] = self._generate_recommendations(trends)
        
        return trends
    
    def _calculate_trend(self, scores: List[int]) -> str:
        """Calculate trend direction from recent scores"""
        if len(scores) < 3:
            return "Insufficient data"
        
        # Simple trend calculation based on first half vs second half
        mid_point = len(scores) // 2
        first_half_avg = statistics.mean(scores[:mid_point])
        second_half_avg = statistics.mean(scores[mid_point:])
        
        if second_half_avg > first_half_avg + 0.5:
            return "Improving"
        elif second_half_avg < first_half_avg - 0.5:
            return "Declining"
        else:
            return "Stable"
    
    def _generate_recommendations(self, trends: Dict) -> List[str]:
        """Generate personalized recommendations based on mood trends"""
        recommendations = []
        
        mood_analysis = trends.get("mood_analysis", {})
        patterns = trends.get("patterns", {})
        
        # Mood-based recommendations
        avg_mood = mood_analysis.get("average_mood", 4)
        if avg_mood < 3:
            recommendations.extend([
                "Consider reaching out to a mental health professional",
                "Try incorporating small daily self-care activities",
                "Focus on basic needs: sleep, nutrition, and gentle movement"
            ])
        elif avg_mood < 5:
            recommendations.extend([
                "Practice daily gratitude exercises",
                "Set small, achievable daily goals",
                "Consider mindfulness or meditation practices"
            ])
        
        # Stress-based recommendations  
        stress_info = patterns.get("stress", {})
        if stress_info.get("trend") == "High":
            recommendations.extend([
                "Try stress-reduction techniques like deep breathing",
                "Consider breaking large tasks into smaller steps",
                "Explore relaxation activities that work for you"
            ])
        
        # Energy-based recommendations
        energy_info = patterns.get("energy", {})
        if energy_info.get("trend") == "Low":
            recommendations.extend([
                "Ensure you're getting adequate sleep",
                "Consider gentle physical activity like walking",
                "Review your daily routine for energy drains"
            ])
        
        return recommendations[:5]  # Limit to top 5 recommendations
    
    def create_check_in_questions(self) -> Dict[str, any]:
        """Generate daily check-in questions"""
        return {
            "mood_score": {
                "question": "On a scale of 1-7, how would you rate your overall mood today?",
                "type": "scale",
                "range": [1, 7],
                "labels": self.mood_scale
            },
            "emotions": {
                "question": "What emotions are you experiencing today? (Select all that apply)",
                "type": "multi_select",
                "options": self.emotion_categories
            },
            "sleep_hours": {
                "question": "How many hours of sleep did you get last night?",
                "type": "number",
                "range": [0, 12]
            },
            "stress_level": {
                "question": "How would you rate your stress level today? (1=very low, 7=very high)",
                "type": "scale",
                "range": [1, 7]
            },
            "energy_level": {
                "question": "How would you rate your energy level today? (1=very low, 7=very high)",
                "type": "scale", 
                "range": [1, 7]
            },
            "social_interaction": {
                "question": "How much social interaction did you have today? (1=none, 7=very much)",
                "type": "scale",
                "range": [1, 7]
            },
            "physical_activity": {
                "question": "How much physical activity did you do today? (1=none, 7=very active)",
                "type": "scale",
                "range": [1, 7]
            },
            "notes": {
                "question": "Is there anything specific you'd like to note about today?",
                "type": "text",
                "optional": True
            }
        }
    
    def save_daily_reflection(self, session_id: str, reflection_data: Dict) -> bool:
        """Save daily reflection entry"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO daily_reflections 
                    (session_id, date, gratitude, accomplishments, challenges, 
                     tomorrow_goals, overall_reflection)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    session_id,
                    reflection_data.get('date', datetime.now().date()),
                    reflection_data.get('gratitude', ''),
                    reflection_data.get('accomplishments', ''),
                    reflection_data.get('challenges', ''),
                    reflection_data.get('tomorrow_goals', ''),
                    reflection_data.get('overall_reflection', '')
                ))
            return True
        except Exception as e:
            print(f"Error saving daily reflection: {e}")
            return False
    
    def get_reflection_prompts(self) -> List[str]:
        """Get daily reflection prompts"""
        return [
            "What are three things you're grateful for today?",
            "What did you accomplish today, no matter how small?",
            "What challenges did you face today, and how did you handle them?", 
            "What is one thing you want to focus on tomorrow?",
            "How are you feeling about your day overall?"
        ]
    
    def export_mood_data(self, session_id: str) -> str:
        """Export mood tracking data as JSON"""
        try:
            entries = self.get_mood_history(session_id, days=90)  # Last 3 months
            trends = self.get_mood_trends(session_id, days=30)
            
            export_data = {
                "export_date": datetime.now().isoformat(),
                "session_id": session_id,
                "mood_entries": entries,
                "trends_analysis": trends,
                "summary": {
                    "total_entries": len(entries),
                    "tracking_period": "90 days",
                    "data_types": ["mood_score", "emotions", "sleep", "stress", "energy"]
                }
            }
            
            return json.dumps(export_data, indent=2, default=str)
        except Exception as e:
            return json.dumps({"error": f"Export failed: {str(e)}"})