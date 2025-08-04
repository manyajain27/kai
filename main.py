#!/usr/bin/env python3

import sys
import time
import json
from ai_agent import AIAgent

def main():
    print("🤖 AI Computer Agent - Production Ready")
    print("=" * 50)
    
    # Initialize the agent
    agent = AIAgent()
    
    # Try to load previous memory
    agent.load_memory()
    
    print("Agent initialized successfully!")
    print(f"Status: {agent.get_status()}")
    
    while True:
        print("\n" + "=" * 50)
        print("Available Commands:")
        print("1. Execute custom task")
        print("2. Open application")
        print("3. Take screenshot")
        print("4. Start monitoring mode")
        print("5. View agent status")
        print("6. Save memory")
        print("7. Test basic functions")
        print("8. AI Natural Language Command")
        print("9. Voice Control")
        print("10. Smart Typing Test")
        print("11. AI Screen Analysis")
        print("12. Exit")
        print("=" * 50)
        
        try:
            choice = input("\nEnter your choice (1-12): ").strip()
            
            if choice == '1':
                execute_custom_task(agent)
            elif choice == '2':
                open_application(agent)
            elif choice == '3':
                take_screenshot(agent)
            elif choice == '4':
                start_monitoring(agent)
            elif choice == '5':
                view_status(agent)
            elif choice == '6':
                agent.save_memory()
            elif choice == '7':
                test_basic_functions(agent)
            elif choice == '8':
                ai_natural_command(agent)
            elif choice == '9':
                voice_control_mode(agent)
            elif choice == '10':
                smart_typing_test(agent)
            elif choice == '11':
                ai_screen_analysis(agent)
            elif choice == '12':
                print("Saving memory and exiting...")
                agent.save_memory()
                agent.stop()
                sys.exit(0)
            else:
                print("Invalid choice. Please try again.")
                
        except KeyboardInterrupt:
            print("\n\nInterrupted by user. Saving and exiting...")
            agent.save_memory()
            agent.stop()
            sys.exit(0)
        except Exception as e:
            print(f"Error: {e}")

def execute_custom_task(agent):
    """Execute a custom task sequence"""
    print("\n--- Custom Task Execution ---")
    
    task_name = input("Enter task name: ")
    
    steps = []
    print("\nEnter task steps (type 'done' when finished):")
    step_num = 1
    
    while True:
        print(f"\nStep {step_num}:")
        action = input("Action type (click/type/key_press/hotkey/move_mouse/scroll/wait/screenshot): ").strip()
        
        if action.lower() == 'done':
            break
        
        if action not in ['click', 'type', 'key_press', 'hotkey', 'move_mouse', 'scroll', 'wait', 'screenshot']:
            print("Invalid action type. Try again.")
            continue
        
        description = input("Description: ")
        
        params = {}
        if action == 'click':
            x = int(input("X coordinate: "))
            y = int(input("Y coordinate: "))
            button = input("Button (left/right/middle) [default: left]: ") or 'left'
            params = {'x': x, 'y': y, 'button': button}
        elif action == 'type':
            text = input("Text to type: ")
            params = {'text': text}
        elif action == 'key_press':
            key = input("Key to press: ")
            params = {'key': key}
        elif action == 'hotkey':
            keys = input("Keys (comma-separated, e.g., ctrl,c): ").split(',')
            keys = [k.strip() for k in keys]
            params = {'keys': keys}
        elif action == 'move_mouse':
            x = int(input("X coordinate: "))
            y = int(input("Y coordinate: "))
            duration = float(input("Duration (seconds) [default: 0.5]: ") or "0.5")
            params = {'x': x, 'y': y, 'duration': duration}
        elif action == 'scroll':
            clicks = int(input("Scroll clicks (positive=up, negative=down): "))
            params = {'clicks': clicks}
        elif action == 'wait':
            duration = float(input("Wait duration (seconds): "))
            params = {'duration': duration}
        elif action == 'screenshot':
            filename = input("Filename (optional): ") or None
            if filename:
                params = {'filename': filename}
        
        steps.append({
            'action': action,
            'params': params,
            'description': description
        })
        
        step_num += 1
    
    if steps:
        task = {
            'name': task_name,
            'steps': steps
        }
        
        print(f"\nExecuting task: {task_name}")
        agent.execute_task_sequence(task)
    else:
        print("No steps defined.")

def open_application(agent):
    """Open an application using template"""
    print("\n--- Open Application ---")
    app_name = input("Enter application name: ")
    
    task = agent.create_task_from_template('open_application', app_name=app_name)
    if task:
        agent.execute_task_sequence(task)
    else:
        print("Could not create task template.")

def take_screenshot(agent):
    """Take a screenshot"""
    print("\n--- Take Screenshot ---")
    filename = input("Enter filename (optional): ") or None
    
    if filename:
        result = agent.execute_action('screenshot', {'filename': filename})
        if result:
            print(f"Screenshot saved as: {filename}")
    else:
        result = agent.execute_action('screenshot')
        if result:
            print("Screenshot taken successfully")

def start_monitoring(agent):
    """Start monitoring mode"""
    print("\n--- Monitoring Mode ---")
    print("Starting monitoring... Press Ctrl+C to stop")
    
    try:
        agent.start_monitoring()
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
        agent.stop()

def view_status(agent):
    """View agent status"""
    print("\n--- Agent Status ---")
    status = agent.get_status()
    for key, value in status.items():
        print(f"{key}: {value}")

def test_basic_functions(agent):
    """Test basic agent functions"""
    print("\n--- Testing Basic Functions ---")
    
    print("1. Testing mouse movement...")
    agent.execute_action('move_mouse', {'x': 100, 'y': 100, 'duration': 1.0})
    
    print("2. Testing mouse click...")
    agent.execute_action('click', {'x': 100, 'y': 100})
    
    print("3. Testing keyboard...")
    agent.execute_action('type', {'text': 'Hello, World!'})
    
    print("4. Testing screenshot...")
    result = agent.execute_action('screenshot')
    if result:
        print("Screenshot test successful")
    
    print("5. Testing key press...")
    agent.execute_action('key_press', {'key': 'backspace'})
    
    print("Basic function tests completed!")

def ai_natural_command(agent):
    """Execute AI natural language command"""
    print("\n--- AI Natural Language Command ---")
    
    if not agent.ai_enabled:
        print("AI features are not available. Please set up GROQ_API_KEY in .env file.")
        return
    
    command = input("Enter natural language command: ")
    
    if command:
        # Try basic pattern matching first for common commands
        command_lower = command.lower()
        
        if "open" in command_lower and "notepad" in command_lower:
            print("Opening Notepad...")
            success = agent.execute_action('open_app_direct', {'app_name': 'notepad'})
            
            # Check if there are additional tasks (like writing text)
            if "write" in command_lower or "writ" in command_lower:
                import time
                time.sleep(2)  # Wait for notepad to open
                
                if agent.ai_enabled and agent.smart_typing:
                    print("AI will write the requested content...")
                    agent.smart_typing.set_typing_style("accurate", human_like=False)
                    
                    # Extract topic from command
                    if "ai" in command_lower and "dangerous" in command_lower:
                        content = agent.ai_brain.generate_text(
                            "Write a 50-word description about how AI can be dangerous",
                            style="professional"
                        )
                    else:
                        # General writing request
                        content = agent.ai_brain.generate_text(
                            f"Write about: {command}",
                            style="professional"
                        )
                    
                    agent.smart_typing.type_intelligently(content, style="professional", auto_correct=True)
            return
        
        elif "calculator" in command_lower or "calculate" in command_lower:
            print("Opening Calculator...")
            success = agent.execute_action('open_app_direct', {'app_name': 'calculator'})
            
            import time
            time.sleep(2)
            
            # Extract calculation
            import re
            math_expression = re.search(r'(\d+[\+\-\*/\d\s]+\d+)', command)
            if math_expression:
                calc_string = math_expression.group(1).replace(' ', '')
                print(f"Calculating: {calc_string}")
                agent.execute_action('type', {'text': calc_string})
                time.sleep(0.5)
                agent.execute_action('key_press', {'key': 'enter'})
            return
        
        elif "screenshot" in command_lower or "capture" in command_lower:
            print("Taking screenshot...")
            agent.execute_action('screenshot')
            return
        
        # Fall back to AI processing (NO CONFIRMATION)
        print("Processing command with AI...")
        
        understanding = agent.ai_brain.understand_natural_command(command)
        
        if "error" not in understanding:
            plan = agent.ai_brain.plan_task(command)
            
            if "steps" in plan and "error" not in plan:
                print("Executing AI plan...")
                agent.execute_task_sequence(plan)
            else:
                print("Could not create executable plan from command.")
        else:
            print("AI is having issues. Please check your GROQ_API_KEY.")

def voice_control_mode(agent):
    """Start voice control mode"""
    print("\n--- Voice Control Mode ---")
    
    if not agent.ai_enabled or not agent.voice_controller:
        print("Voice control is not available. Please install speech recognition dependencies.")
        return
    
    print("Voice control starting... Say 'computer' followed by your command, or 'stop listening' to exit.")
    print("Available voices:")
    agent.voice_controller.list_available_voices()
    
    voice_choice = input("Choose voice (enter number, or press Enter for default): ")
    if voice_choice.isdigit():
        agent.voice_controller.set_voice_properties(voice_id=int(voice_choice))
    
    def voice_callback(command):
        print(f"Voice command received: {command}")
        result = agent.voice_controller.process_voice_command(command)
        
        if result and result.get("action") == "stop":
            agent.voice_controller.stop_listening()
            return
        
        # Execute the voice command
        if result:
            if result.get("action") == "type":
                agent.execute_action("type", {"text": result.get("text", "")})
            elif result.get("action") == "screenshot":
                agent.execute_action("screenshot")
            elif result.get("action") == "open_app":
                task = agent.create_task_from_template('open_application', app_name=result.get("app_name", ""))
                if task:
                    agent.execute_task_sequence(task)
    
    try:
        agent.voice_controller.start_continuous_listening(callback=voice_callback)
        input("Press Enter to stop voice control...")
        agent.voice_controller.stop_listening()
    except Exception as e:
        print(f"Voice control error: {e}")

def smart_typing_test(agent):
    """Test smart typing features"""
    print("\n--- Smart Typing Test ---")
    
    if not agent.ai_enabled or not agent.smart_typing:
        print("Smart typing is not available. Please set up GROQ_API_KEY in .env file.")
        return
    
    print("1. Type with auto-correction")
    print("2. Type with AI enhancement")
    print("3. Text completion test")
    print("4. Format text")
    print("5. Accurate typing (no typos)")
    print("6. Configure typing speed")
    
    choice = input("Choose test (1-6): ")
    
    if choice == '1':
        text = input("Enter text with typos: ")
        print("Typing with auto-correction...")
        agent.smart_typing.type_intelligently(text, auto_correct=True)
    
    elif choice == '2':
        text = input("Enter text to enhance: ")
        context = input("Enter context (optional): ")
        style = input("Enter style (normal/professional/casual/technical): ") or "normal"
        print("Typing with AI enhancement...")
        agent.smart_typing.type_intelligently(text, context=context, style=style)
    
    elif choice == '3':
        partial = input("Enter partial text to complete: ")
        completion = agent.smart_typing.complete_text(partial)
        print(f"AI Completion: {completion}")
        
        if input("Type the completion? (y/n): ").lower() == 'y':
            agent.smart_typing.type_intelligently(completion)
    
    elif choice == '4':
        text = input("Enter text to format: ")
        formatted = agent.smart_typing.smart_format(text)
        print(f"Formatted text: {formatted}")
        
        if input("Type the formatted text? (y/n): ").lower() == 'y':
            agent.smart_typing.type_intelligently(formatted)
    
    elif choice == '5':
        text = input("Enter text to type accurately: ")
        print("Typing with perfect accuracy...")
        agent.smart_typing.set_typing_style("accurate", human_like=False)
        agent.smart_typing.type_intelligently(text, auto_correct=True)
    
    elif choice == '6':
        print("Current settings:", agent.smart_typing.get_typing_stats())
        speed = input("Choose speed (slow/normal/fast/accurate/instant): ") or "normal"
        human_like = input("Human-like typing? (y/n): ").lower() == 'y'
        agent.smart_typing.set_typing_style(speed, human_like)
        print(f"Updated to {speed} speed, human-like: {human_like}")

def ai_screen_analysis(agent):
    """Analyze screen with AI"""
    print("\n--- AI Screen Analysis ---")
    
    if not agent.ai_enabled or not agent.ai_brain:
        print("AI screen analysis is not available. Please set up GROQ_API_KEY in .env file.")
        return
    
    context = input("Enter context for analysis (optional): ")
    
    print("Taking screenshot and analyzing...")
    screenshot = agent.screen.take_screenshot()
    
    analysis = agent.ai_brain.analyze_screen(screenshot, context)
    print(f"\nAI Analysis:\n{analysis}")
    
    # Ask if user wants to act on the analysis
    if input("\nWould you like the AI to suggest actions based on this analysis? (y/n): ").lower() == 'y':
        action_prompt = f"Based on this screen analysis, suggest specific actions I can take: {analysis}"
        suggestions = agent.ai_brain.generate_text(action_prompt, context="Action planning")
        print(f"\nAI Suggestions:\n{suggestions}")

if __name__ == "__main__":
    main()