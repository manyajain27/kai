import time
import json
import threading
import subprocess
import os
from datetime import datetime
from keyboard_controller import KeyboardController
from mouse_controller import MouseController
from screen_controller import ScreenController
from ai_brain import AIBrain
from smart_typing import SmartTyping
from voice_controller import VoiceController

class AIAgent:
    def __init__(self, config=None):
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        self.screen = ScreenController()
        
        # Initialize AI components
        try:
            self.ai_brain = AIBrain()
            self.smart_typing = SmartTyping(self.ai_brain)
            self.voice_controller = VoiceController(self.ai_brain)
            self.ai_enabled = True
        except Exception as e:
            print(f"Warning: AI features disabled - {e}")
            self.ai_brain = None
            self.smart_typing = None
            self.voice_controller = None
            self.ai_enabled = False
        
        self.config = config or self._load_default_config()
        self.is_running = False
        self.current_task = None
        self.task_history = []
        self.memory = {}
        
        self.action_delay = self.config.get('action_delay', 0.1)
        self.thinking_enabled = self.config.get('thinking_enabled', True)
        self.logging_enabled = self.config.get('logging_enabled', True)
    
    def _load_default_config(self):
        """Load default configuration"""
        return {
            'action_delay': 0.1,
            'thinking_enabled': True,
            'logging_enabled': True,
            'max_retries': 3,
            'screenshot_interval': 1.0,
            'failsafe_enabled': True
        }
    
    def log(self, message, level='INFO'):
        """Log messages with timestamp"""
        if self.logging_enabled:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{timestamp}] [{level}] {message}")
    
    def think(self, situation, context=None):
        """Analyze situation and plan next action"""
        if not self.thinking_enabled:
            return "proceed"
        
        self.log(f"Thinking about: {situation}")
        
        if context:
            self.log(f"Context: {context}")
        
        # Store in memory for future reference
        self.memory[datetime.now().isoformat()] = {
            'situation': situation,
            'context': context,
            'screen_state': self._capture_screen_state()
        }
        
        # Use AI for decision making if available
        if self.ai_enabled and self.ai_brain:
            decision = self.ai_brain.make_decision(situation, context=str(context))
            decision = decision.split()[0].lower()  # Extract first word as decision
        else:
            # Simple decision logic fallback
            decision = self._make_decision(situation, context)
        
        self.log(f"Decision: {decision}")
        return decision
    
    def _capture_screen_state(self):
        """Capture current screen state for memory"""
        try:
            screenshot = self.screen.take_screenshot()
            # Store basic screen info instead of full image to save memory
            return {
                'timestamp': datetime.now().isoformat(),
                'screen_size': (self.screen.screen_width, self.screen.screen_height),
                'mouse_position': self.mouse.get_position()
            }
        except Exception as e:
            self.log(f"Error capturing screen state: {e}", 'ERROR')
            return None
    
    def _make_decision(self, situation, context):
        """Make decision based on situation and context"""
        # This is where you would integrate with AI models
        # For now, using simple rule-based logic
        
        if "error" in situation.lower():
            return "retry"
        elif "complete" in situation.lower():
            return "next_task"
        elif "wait" in situation.lower():
            return "wait"
        else:
            return "proceed"
    
    def execute_action(self, action_type, params=None):
        """Execute a specific action"""
        params = params or {}
        
        self.log(f"Executing action: {action_type} with params: {params}")
        
        try:
            if action_type == "click":
                x = params.get('x')
                y = params.get('y')
                button = params.get('button', 'left')
                self.mouse.click(x, y, button=button)
            
            elif action_type == "type":
                text = params.get('text', '')
                delay = params.get('delay', 0.01)
                
                # Use smart typing if available
                if self.ai_enabled and self.smart_typing:
                    context = params.get('context', '')
                    style = params.get('style', 'normal')
                    auto_correct = params.get('auto_correct', True)
                    self.smart_typing.type_intelligently(text, context=context, style=style, auto_correct=auto_correct)
                else:
                    self.keyboard.type_text(text, delay=delay)
            
            elif action_type == "key_press":
                key = params.get('key')
                self.keyboard.press_key(key)
            
            elif action_type == "hotkey":
                keys = params.get('keys', [])
                self.keyboard.press_keys(keys)
            
            elif action_type == "move_mouse":
                x = params.get('x')
                y = params.get('y')
                duration = params.get('duration', 0.5)
                self.mouse.move_to(x, y, duration=duration)
            
            elif action_type == "scroll":
                clicks = params.get('clicks', 3)
                x = params.get('x')
                y = params.get('y')
                self.mouse.scroll(clicks, x, y)
            
            elif action_type == "drag":
                start_x = params.get('start_x')
                start_y = params.get('start_y')
                end_x = params.get('end_x')
                end_y = params.get('end_y')
                duration = params.get('duration', 1.0)
                self.mouse.click_and_drag(start_x, start_y, end_x, end_y, duration)
            
            elif action_type == "screenshot":
                filename = params.get('filename')
                region = params.get('region')
                return self.screen.take_screenshot(region=region, filename=filename)
            
            elif action_type == "wait":
                duration = params.get('duration', 1.0)
                time.sleep(duration)
            
            elif action_type == "find_image":
                template_path = params.get('template_path')
                confidence = params.get('confidence', 0.8)
                region = params.get('region')
                return self.screen.find_image_on_screen(template_path, confidence, region)
            
            elif action_type == "wait_for_image":
                template_path = params.get('template_path')
                timeout = params.get('timeout', 10)
                confidence = params.get('confidence', 0.8)
                region = params.get('region')
                return self.screen.wait_for_image(template_path, timeout, confidence, region)
            
            elif action_type == "ai_analyze_screen":
                if self.ai_enabled and self.ai_brain:
                    screenshot = self.screen.take_screenshot()
                    context = params.get('context', '')
                    analysis = self.ai_brain.analyze_screen(screenshot, context)
                    self.log(f"AI Screen Analysis: {analysis}")
                    return analysis
                else:
                    self.log("AI not available for screen analysis", 'WARNING')
                    return None
            
            elif action_type == "voice_command":
                if self.ai_enabled and self.voice_controller:
                    command = params.get('command', '')
                    if command:
                        result = self.voice_controller.process_voice_command(command)
                        return result
                    else:
                        # Listen for voice command
                        self.voice_controller.speak("What would you like me to do?")
                        voice_input = self.voice_controller.listen_once()
                        if voice_input:
                            result = self.voice_controller.process_voice_command(voice_input)
                            return result
                else:
                    self.log("Voice control not available", 'WARNING')
                    return None
            
            elif action_type == "open_app_direct":
                app_name = params.get('app_name', '')
                if app_name:
                    try:
                        # Try direct Windows command
                        if app_name.lower() == 'notepad':
                            subprocess.Popen(['notepad.exe'])
                        elif app_name.lower() == 'calculator':
                            subprocess.Popen(['calc.exe'])
                        elif app_name.lower() == 'paint':
                            subprocess.Popen(['mspaint.exe'])
                        else:
                            # Try generic approach
                            subprocess.Popen([f'{app_name}.exe'])
                        
                        self.log(f"Opened {app_name} directly")
                        return True
                    except Exception as e:
                        self.log(f"Failed to open {app_name} directly: {e}", 'ERROR')
                        return False
            
            else:
                self.log(f"Unknown action type: {action_type}", 'ERROR')
                return False
            
            time.sleep(self.action_delay)
            return True
            
        except Exception as e:
            self.log(f"Error executing action {action_type}: {e}", 'ERROR')
            return False
    
    def execute_task_sequence(self, task_sequence):
        """Execute a sequence of tasks"""
        self.current_task = task_sequence
        self.log(f"Starting task sequence: {task_sequence.get('name', 'Unnamed task')}")
        
        for step_index, step in enumerate(task_sequence.get('steps', [])):
            if not self.is_running:
                break
            
            self.log(f"Executing step {step_index + 1}: {step.get('description', 'No description')}")
            
            # Think about the current step
            decision = self.think(f"About to execute step: {step.get('description')}", 
                                {"step_index": step_index, "total_steps": len(task_sequence.get('steps', []))})
            
            if decision == "skip":
                self.log("Skipping step based on decision")
                continue
            elif decision == "stop":
                self.log("Stopping task sequence based on decision")
                break
            
            # Execute the action
            action_type = step.get('action')
            params = step.get('params', {})
            
            success = self.execute_action(action_type, params)
            
            if not success:
                self.log(f"Step {step_index + 1} failed", 'ERROR')
                
                # Decide what to do on failure
                failure_decision = self.think(f"Step failed: {step.get('description')}", 
                                            {"step_index": step_index, "error": "execution_failed"})
                
                if failure_decision == "retry":
                    self.log("Retrying failed step")
                    success = self.execute_action(action_type, params)
                elif failure_decision == "continue":
                    self.log("Continuing despite failure")
                    continue
                else:
                    self.log("Stopping due to failure")
                    break
            
            # Wait between steps if configured
            step_delay = step.get('delay', 0)
            if step_delay > 0:
                time.sleep(step_delay)
        
        self.log("Task sequence completed")
        self.task_history.append({
            'task': task_sequence,
            'completed_at': datetime.now().isoformat(),
            'success': True
        })
    
    def start_monitoring(self):
        """Start monitoring mode"""
        self.is_running = True
        self.log("Starting monitoring mode")
        
        while self.is_running:
            try:
                # Take periodic screenshots for analysis
                screenshot = self.screen.take_screenshot()
                
                # Analyze screen and decide on actions
                # This is where AI vision models would be integrated
                
                time.sleep(self.config.get('screenshot_interval', 1.0))
                
            except KeyboardInterrupt:
                self.log("Monitoring interrupted by user")
                break
            except Exception as e:
                self.log(f"Error in monitoring: {e}", 'ERROR')
                time.sleep(1)
    
    def stop(self):
        """Stop the agent"""
        self.is_running = False
        self.log("Agent stopped")
    
    def save_memory(self, filename='agent_memory.json'):
        """Save agent memory to file"""
        try:
            with open(filename, 'w') as f:
                json.dump({
                    'memory': self.memory,
                    'task_history': self.task_history,
                    'config': self.config
                }, f, indent=2, default=str)
            self.log(f"Memory saved to {filename}")
        except Exception as e:
            self.log(f"Error saving memory: {e}", 'ERROR')
    
    def load_memory(self, filename='agent_memory.json'):
        """Load agent memory from file"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
                self.memory = data.get('memory', {})
                self.task_history = data.get('task_history', [])
                if 'config' in data:
                    self.config.update(data['config'])
            self.log(f"Memory loaded from {filename}")
        except FileNotFoundError:
            self.log(f"Memory file {filename} not found")
        except Exception as e:
            self.log(f"Error loading memory: {e}", 'ERROR')
    
    def create_task_from_template(self, task_name, **kwargs):
        """Create task from predefined templates"""
        templates = {
            'open_application': {
                'name': 'Open Application',
                'steps': [
                    {'action': 'hotkey', 'params': {'keys': ['win', 'r']}, 'description': 'Open Run dialog'},
                    {'action': 'wait', 'params': {'duration': 0.5}},
                    {'action': 'type', 'params': {'text': kwargs.get('app_name', '')}, 'description': 'Type application name'},
                    {'action': 'wait', 'params': {'duration': 0.5}},
                    {'action': 'key_press', 'params': {'key': 'enter'}, 'description': 'Press enter to open'}
                ]
            },
            'copy_paste_text': {
                'name': 'Copy and Paste Text',
                'steps': [
                    {'action': 'hotkey', 'params': {'keys': ['ctrl', 'a']}, 'description': 'Select all'},
                    {'action': 'hotkey', 'params': {'keys': ['ctrl', 'c']}, 'description': 'Copy'},
                    {'action': 'click', 'params': kwargs.get('target_location', {}), 'description': 'Click target location'},
                    {'action': 'hotkey', 'params': {'keys': ['ctrl', 'v']}, 'description': 'Paste'}
                ]
            },
            'take_screenshot': {
                'name': 'Take Screenshot',
                'steps': [
                    {'action': 'screenshot', 'params': {'filename': kwargs.get('filename', 'screenshot.png')}, 'description': 'Take screenshot'}
                ]
            },
            'ai_task_planning': {
                'name': 'AI Task Planning',
                'steps': [
                    {'action': 'ai_analyze_screen', 'params': {'context': kwargs.get('context', '')}, 'description': 'Analyze current screen'},
                    {'action': 'wait', 'params': {'duration': 1}, 'description': 'Process analysis'}
                ]
            },
            'voice_guided_action': {
                'name': 'Voice Guided Action',
                'steps': [
                    {'action': 'voice_command', 'params': {}, 'description': 'Listen for voice command'},
                    {'action': 'wait', 'params': {'duration': 0.5}, 'description': 'Process command'}
                ]
            }
        }
        
        return templates.get(task_name)
    
    def get_status(self):
        """Get current agent status"""
        status = {
            'is_running': self.is_running,
            'current_task': self.current_task.get('name', 'None') if self.current_task else 'None',
            'memory_entries': len(self.memory),
            'completed_tasks': len(self.task_history),
            'screen_size': (self.screen.screen_width, self.screen.screen_height),
            'mouse_position': self.mouse.get_position(),
            'ai_enabled': self.ai_enabled
        }
        
        if self.ai_enabled:
            status['voice_listening'] = self.voice_controller.listening if self.voice_controller else False
            status['smart_typing_enabled'] = self.smart_typing is not None
        
        return status