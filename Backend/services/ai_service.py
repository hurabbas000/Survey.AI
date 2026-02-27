import openai
import json
import re
from typing import List, Dict, Any, Optional
from collections import Counter
import os

class AIService:
    """Enhanced AI service for advanced survey analysis and insights generation"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    async def generate_survey_questions(self, goal: str, num_questions: int = 5) -> List[Dict[str, Any]]:
        """Generate survey questions based on goal with enhanced variety"""
        
        prompt = f"""
        Generate {num_questions} diverse and engaging survey questions based on this goal: "{goal}"
        
        Return a JSON array with each question having:
        - text: the question text (clear, concise, engaging)
        - type: one of "mcq", "rating", "open", or "boolean"
        - options: array of options (only for mcq type, 3-5 options)
        - required: boolean (mix of required and optional questions)
        - follow_up_logic: object with "trigger" and "follow_up_question" (optional)
        
        Guidelines:
        - Mix question types for engagement
        - Start with easier questions, progress to more specific ones
        - Include at least one demographic or contextual question
        - Use clear, non-leading language
        - For rating questions, use 1-5 scale
        - For MCQ, provide mutually exclusive options
        
        Example format:
        [
            {{
                "text": "How satisfied are you with our service?",
                "type": "rating",
                "required": true
            }},
            {{
                "text": "Which features do you use most often?",
                "type": "mcq",
                "options": ["Feature A", "Feature B", "Feature C", "Feature D"],
                "required": true
            }}
        ]
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert survey designer who creates engaging, effective questions that gather actionable insights."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content
            # Clean up the response to extract JSON
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                questions_data = json.loads(json_match.group())
                # Add question IDs
                for i, question in enumerate(questions_data):
                    question['question_id'] = i + 1
                return questions_data
            else:
                raise ValueError("Could not parse JSON from response")
                
        except Exception as e:
            print(f"Error generating questions: {e}")
            # Fallback questions
            return [
                {
                    "question_id": 1,
                    "text": f"How would you rate your experience with {goal}?",
                    "type": "rating",
                    "required": True
                },
                {
                    "question_id": 2,
                    "text": "What aspects do you think could be improved?",
                    "type": "open",
                    "required": True
                }
            ]
    
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of text using OpenAI"""
        
        prompt = f"""
        Analyze the sentiment of this text: "{text}"
        
        Return JSON with:
        - overall_sentiment: "Positive", "Negative", or "Neutral"
        - confidence: score from 0 to 1
        - emotions: array of detected emotions (e.g., ["satisfied", "frustrated", "excited"])
        - intensity: "Low", "Medium", or "High"
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a sentiment analysis expert. Provide accurate, nuanced sentiment analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=500
            )
            
            content = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"overall_sentiment": "Neutral", "confidence": 0.5}
                
        except Exception as e:
            print(f"Error analyzing sentiment: {e}")
            return {"overall_sentiment": "Neutral", "confidence": 0.5}
    
    async def extract_themes(self, responses_text: List[str]) -> List[Dict[str, Any]]:
        """Extract themes from response texts using clustering and AI"""
        
        # Combine all text for analysis
        combined_text = " ".join(responses_text[:50])  # Limit to avoid token limits
        
        prompt = f"""
        Analyze these survey responses and extract key themes and patterns:
        
        Responses: {combined_text}
        
        Return JSON with:
        - themes: array of theme objects, each with:
          - name: theme name (concise, descriptive)
          - count: how many responses mention this theme
          - sentiment: "Positive", "Negative", or "Neutral"
          - examples: array of 2-3 representative quotes
          - keywords: array of key terms related to this theme
        
        Focus on actionable insights and recurring patterns.
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at qualitative data analysis, skilled at identifying patterns and themes in text data."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result.get('themes', [])
            else:
                return []
                
        except Exception as e:
            print(f"Error extracting themes: {e}")
            # Fallback: simple keyword extraction
            return self._extract_themes_fallback(responses_text)
    
    def _extract_themes_fallback(self, responses_text: List[str]) -> List[Dict[str, Any]]:
        """Fallback theme extraction using simple keyword analysis"""
        # Common survey themes and keywords
        theme_keywords = {
            "Service Quality": ["service", "quality", "support", "help", "staff"],
            "Product Features": ["feature", "functionality", "capability", "tool"],
            "User Experience": ["experience", "easy", "difficult", "interface", "design"],
            "Pricing": ["price", "cost", "value", "expensive", "cheap"],
            "Communication": ["communication", "information", "updates", "clarity"]
        }
        
        themes = []
        for theme_name, keywords in theme_keywords.items():
            count = 0
            examples = []
            
            for text in responses_text:
                text_lower = text.lower()
                if any(keyword in text_lower for keyword in keywords):
                    count += 1
                    if len(examples) < 3:
                        examples.append(text[:100] + "..." if len(text) > 100 else text)
            
            if count > 0:
                themes.append({
                    "name": theme_name,
                    "count": count,
                    "sentiment": "Neutral",
                    "examples": examples,
                    "keywords": keywords
                })
        
        return sorted(themes, key=lambda x: x['count'], reverse=True)[:5]
    
    async def identify_pain_points(self, themes: List[Dict[str, Any]], responses_text: List[str]) -> List[Dict[str, Any]]:
        """Identify pain points from themes and responses"""
        
        # Focus on negative themes and complaints
        negative_themes = [theme for theme in themes if theme.get('sentiment') == 'Negative']
        
        if not negative_themes:
            return []
        
        combined_text = " ".join(responses_text[:30])
        
        prompt = f"""
        Based on these themes and survey responses, identify specific pain points and problems:
        
        Themes: {json.dumps(negative_themes, indent=2)}
        Sample Responses: {combined_text}
        
        Return JSON with:
        - pain_points: array of pain point objects, each with:
          - theme: related theme name
          - problem: specific problem statement
          - severity: "High", "Medium", or "Low"
          - frequency: how often mentioned
          - examples: array of 2-3 quotes illustrating the problem
          - suggested_fix: brief suggestion for addressing this issue
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert at identifying customer pain points and problems from feedback data."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result.get('pain_points', [])
            else:
                return []
                
        except Exception as e:
            print(f"Error identifying pain points: {e}")
            return []
    
    async def generate_recommendations(self, themes: List[Dict[str, Any]], pain_points: List[Dict[str, Any]], survey_goal: str) -> List[Dict[str, Any]]:
        """Generate actionable recommendations based on insights"""
        
        prompt = f"""
        Based on these survey insights and the original goal, generate actionable recommendations:
        
        Survey Goal: {survey_goal}
        Key Themes: {json.dumps(themes[:3], indent=2)}
        Pain Points: {json.dumps(pain_points[:3], indent=2)}
        
        Return JSON with:
        - recommendations: array of recommendation objects, each with:
          - title: brief, actionable title
          - description: detailed explanation of the recommendation
          - priority: "High", "Medium", or "Low"
          - category: "Quick Win", "Strategic", "Long-term"
          - impact: expected impact ("High", "Medium", "Low")
          - effort: implementation effort ("High", "Medium", "Low")
          - theme: related theme name
          - metrics: how to measure success
          - timeline: suggested implementation timeline
        
        Focus on practical, measurable recommendations that directly address the survey goal.
        """
        
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a strategic consultant who provides actionable, data-driven recommendations based on survey insights."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.4,
                max_tokens=2000
            )
            
            content = response.choices[0].message.content
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result.get('recommendations', [])
            else:
                return []
                
        except Exception as e:
            print(f"Error generating recommendations: {e}")
            # Fallback recommendations
            return [
                {
                    "title": "Address Most Common Pain Points",
                    "description": "Focus on resolving the most frequently mentioned issues.",
                    "priority": "High",
                    "category": "Quick Win",
                    "impact": "High",
                    "effort": "Medium",
                    "theme": pain_points[0]['theme'] if pain_points else "General",
                    "metrics": "Reduction in complaints",
                    "timeline": "1-2 months"
                }
            ]
    
    async def generate_comprehensive_insights(self, survey_data: Dict[str, Any], responses_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive AI insights for a survey"""
        
        # Extract text responses for analysis
        response_texts = []
        for response in responses_data:
            for answer in response.get('responses', []):
                if isinstance(answer.get('answer'), str) and len(answer['answer'].strip()) > 10:
                    response_texts.append(answer['answer'])
                if answer.get('follow_up') and len(answer['follow_up'].strip()) > 10:
                    response_texts.append(answer['follow_up'])
        
        # Generate insights
        themes = await self.extract_themes(response_texts)
        pain_points = await self.identify_pain_points(themes, response_texts)
        recommendations = await self.generate_recommendations(themes, pain_points, survey_data.get('goal', ''))
        
        # Calculate overall sentiment
        overall_sentiment = "Neutral"
        if themes:
            sentiment_counts = Counter(theme.get('sentiment', 'Neutral') for theme in themes)
            if sentiment_counts['Positive'] > sentiment_counts['Negative']:
                overall_sentiment = "Positive"
            elif sentiment_counts['Negative'] > sentiment_counts['Positive']:
                overall_sentiment = "Negative"
        
        return {
            "themes": themes,
            "sentiment": {
                "overall": overall_sentiment,
                "themes": {theme['name']: theme.get('sentiment', 'Neutral') for theme in themes}
            },
            "pain_points": pain_points,
            "recommendations": recommendations,
            "response_count": len(responses_data),
            "insight_quality": "high" if len(themes) > 2 else "medium"
        }

# Global AI service instance
ai_service = AIService()
