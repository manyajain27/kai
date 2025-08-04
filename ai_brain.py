import os
import base64
import json
from groq import Groq
from dotenv import load_dotenv
import cv2
import numpy as np
from PIL import Image
import io

load_dotenv()

class AIBrain:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv('GROQ_API_KEY')
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not found. Please set it in .env file or pass it directly.")
        
        self.client = Groq(api_key=self.api_key)
        self.conversation_history = []
        
    def encode_image_to_base64(self, image_path):
        """Convert image to base64 string"""
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')
    
    def pil_to_base64(self, pil_image):
        """Convert PIL image to base64 string"""
        buffer = io.BytesIO()
        pil_image.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    def analyze_screen(self, screenshot_path_or_pil, task_context=""):
        """Analyze screenshot and provide intelligent insights"""
        try:
            if isinstance(screenshot_path_or_pil, str):
                image_base64 = self.encode_image_to_base64(screenshot_path_or_pil)
            else:
                image_base64 = self.pil_to_base64(screenshot_path_or_pil)
            
            # Try multiple vision models in order of preference
            vision_models = [
                "llama-3.2-90b-vision-preview",
                "llama-3.2-11b-vision-preview", 
                "llava-v1.5-7b-4096-preview"
            ]
            
            prompt = f"""
            You are an AI assistant that can see and understand computer screens. 
            Analyze this screenshot and provide intelligent insights.
            
            Task context: {task_context}
            
            Please provide:
            1. What do you see on the screen?
            2. What applications or windows are open?
            3. What actions could be taken next?
            4. Any clickable elements or interactive areas?
            5. Coordinate suggestions for important elements (if visible)
            
            Be specific and actionable in your response.
            """
            
            for model in vision_models:
                try:
                    response = self.client.chat.completions.create(
                        model=model,
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": prompt},
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:image/png;base64,{image_base64}"
                                        }
                                    }
                                ]
                            }
                        ],
                        max_tokens=1000,
                        temperature=0.7
                    )
                    
                    return response.choices[0].message.content
                except Exception as model_error:
                    print(f"Failed with model {model}: {model_error}")
                    continue
            
            # If all vision models fail, provide a text-based analysis
            return self._fallback_screen_analysis(task_context)
            
        except Exception as e:
            return f"Error analyzing screen: {str(e)}"
    
    def _fallback_screen_analysis(self, task_context=""):
        """Provide basic screen analysis without vision"""
        analysis = f"""
        Screen Analysis (Text-based fallback):
        
        Context: {task_context if task_context else "General screen analysis"}
        
        I cannot see the screen image, but I can suggest common actions:
        
        1. Common Windows actions:
           - Press Win+R to open Run dialog
           - Press Alt+Tab to switch windows
           - Press Win+D to show desktop
           - Press Ctrl+C/V for copy/paste
        
        2. If you're in a text editor:
           - Use Ctrl+S to save
           - Use Ctrl+A to select all
           - Use Ctrl+Z for undo
        
        3. If you're in a web browser:
           - Use Ctrl+T for new tab
           - Use Ctrl+L to focus address bar
           - Use F5 to refresh
        
        For specific help, please describe what you see on screen.
        """
        
        return analysis
    
    def plan_task(self, user_request, screen_analysis="", context=""):
        """Create intelligent task plan based on user request"""
        prompt = f"""
        You are an AI assistant that helps plan computer automation tasks.
        
        User Request: {user_request}
        Screen Analysis: {screen_analysis}
        Context: {context}
        
        Available actions: open_app_direct, click, type, key_press, hotkey, move_mouse, scroll, wait, screenshot
        
        IMPORTANT: 
        - For opening applications, ALWAYS use "open_app_direct" action first
        - For calculations, open calculator FIRST, then type the expression
        - Add appropriate wait times between actions
        - Be specific about application names (notepad, calc, calculator, etc.)
        
        Create a detailed step-by-step plan to accomplish this task.
        
        Return your response as a JSON object with this structure:
        {{
            "plan_name": "Task name",
            "estimated_time": "X seconds",
            "steps": [
                {{
                    "step_number": 1,
                    "action": "open_app_direct",
                    "params": {{"app_name": "calculator"}},
                    "description": "Open calculator application",
                    "wait_after": 2.0
                }},
                {{
                    "step_number": 2,
                    "action": "type",
                    "params": {{"text": "1+2+3+4+5"}},
                    "description": "Type the calculation",
                    "wait_after": 0.5
                }},
                {{
                    "step_number": 3,
                    "action": "key_press",
                    "params": {{"key": "enter"}},
                    "description": "Execute calculation",
                    "wait_after": 1.0
                }}
            ],
            "success_criteria": "How to know task is complete",
            "fallback_actions": ["What to do if task fails"]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an expert computer automation assistant. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            
            # Try to extract JSON from response
            try:
                # Find JSON block in response
                start = content.find('{')
                end = content.rfind('}') + 1
                if start != -1 and end != -1:
                    json_content = content[start:end]
                    return json.loads(json_content)
                else:
                    # Fallback: return structured response
                    return self._create_fallback_plan(user_request, content)
            except json.JSONDecodeError:
                return self._create_fallback_plan(user_request, content)
                
        except Exception as e:
            return {"error": f"Error planning task: {str(e)}"}
    
    def _create_fallback_plan(self, user_request, ai_response):
        """Create a fallback plan structure"""
        return {
            "plan_name": f"Plan for: {user_request}",
            "estimated_time": "Unknown",
            "steps": [
                {
                    "step_number": 1,
                    "action": "screenshot",
                    "params": {},
                    "description": "Take screenshot to analyze current state",
                    "wait_after": 1.0
                }
            ],
            "ai_suggestion": ai_response,
            "success_criteria": "Manual verification needed",
            "fallback_actions": ["Ask user for guidance"]
        }
    
    def make_decision(self, situation, options=None, context=""):
        """Make intelligent decisions based on current situation"""
        options_text = ""
        if options:
            options_text = f"Available options: {', '.join(options)}"
        
        prompt = f"""
        You are an AI decision maker for computer automation.
        
        Current Situation: {situation}
        Context: {context}
        {options_text}
        
        Make a decision on what to do next. Consider:
        - Safety and avoiding destructive actions
        - Efficiency and speed
        - User intent and goals
        - Current screen state
        
        Respond with a single word decision followed by a brief explanation.
        
        If options were provided, choose one of them.
        Common decisions: continue, retry, stop, wait, alternative_approach
        """
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are a decisive AI assistant. Be concise."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"continue - Error making decision: {str(e)}"
    
    def generate_text(self, prompt, context="", style="normal"):
        """Generate text content intelligently"""
        system_prompts = {
            "normal": "You are a helpful AI assistant.",
            "professional": "You are a professional business assistant. Use formal language.",
            "casual": "You are a casual, friendly assistant. Use informal language.",
            "technical": "You are a technical expert. Use precise, technical language."
        }
        
        full_prompt = f"""
        Context: {context}
        
        Request: {prompt}
        
        Generate appropriate text content based on the request.
        """
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": system_prompts.get(style, system_prompts["normal"])},
                    {"role": "user", "content": full_prompt}
                ],
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating text: {str(e)}"
    
    def understand_natural_command(self, command):
        """Convert natural language to actionable commands"""
        
        # Quick pattern matching for common commands first
        command_lower = command.lower()
        
        if "open" in command_lower:
            return {
                "intent": "open application",
                "actions": [{"type": "open_app", "description": "open application", "confidence": 0.9}],
                "clarifications_needed": [],
                "estimated_complexity": "low"
            }
        elif "screenshot" in command_lower or "capture" in command_lower:
            return {
                "intent": "take screenshot",
                "actions": [{"type": "screenshot", "description": "take screenshot", "confidence": 0.9}],
                "clarifications_needed": [],
                "estimated_complexity": "low"
            }
        elif "type" in command_lower or "write" in command_lower:
            return {
                "intent": "type text",
                "actions": [{"type": "type", "description": "type text", "confidence": 0.9}],
                "clarifications_needed": [],
                "estimated_complexity": "low"
            }
        
        # Fall back to AI analysis
        prompt = f"""
        Convert this natural language command into specific computer actions:
        
        Command: "{command}"
        
        Analyze what the user wants to do and respond with a JSON object:
        {{
            "intent": "primary goal",
            "actions": [
                {{
                    "type": "action_type",
                    "description": "what to do",
                    "confidence": 0.9
                }}
            ],
            "clarifications_needed": ["any unclear aspects"],
            "estimated_complexity": "low/medium/high"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are an expert at understanding user intentions. Respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.3
            )
            
            content = response.choices[0].message.content
            start = content.find('{')
            end = content.rfind('}') + 1
            
            if start != -1 and end != -1:
                json_content = content[start:end]
                return json.loads(json_content)
            else:
                return {"error": "Could not parse response", "raw_response": content}
                
        except Exception as e:
            return {"error": f"Error understanding command: {str(e)}"}
    
    def add_to_conversation(self, role, content):
        """Add message to conversation history"""
        self.conversation_history.append({"role": role, "content": content})
        
        # Keep only last 10 messages to avoid token limits
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]
    
    def get_conversation_context(self):
        """Get current conversation context"""
        return self.conversation_history
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []