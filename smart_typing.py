import time
import re
from keyboard_controller import KeyboardController
from ai_brain import AIBrain

class SmartTyping:
    def __init__(self, ai_brain=None):
        self.keyboard = KeyboardController()
        self.ai_brain = ai_brain or AIBrain()
        
        # Auto-correction dictionary
        self.corrections = {
            'teh': 'the',
            'recieve': 'receive',
            'seperate': 'separate',
            'definately': 'definitely',
            'occured': 'occurred',
            'accomodate': 'accommodate',
            'beleive': 'believe',
            'neccessary': 'necessary',
            'embarass': 'embarrass',
            'existance': 'existence'
        }
        
        # Common text expansions
        self.expansions = {
            'btw': 'by the way',
            'omg': 'oh my god',
            'lol': 'laugh out loud',
            'brb': 'be right back',
            'ttyl': 'talk to you later',
            'imo': 'in my opinion',
            'fyi': 'for your information',
            'asap': 'as soon as possible',
            'etc': 'et cetera',
            'ie': 'that is'
        }
        
        # Typing patterns
        self.typing_speed = 0.05  # Default typing speed
        self.human_like = True   # Add natural typing variations
        
    def type_intelligently(self, text, context="", style="normal", auto_correct=True, expand_abbreviations=True):
        """Type text with AI enhancements"""
        
        # Process text through AI if needed
        if context or style != "normal":
            enhanced_text = self.ai_brain.generate_text(text, context=context, style=style)
            text = enhanced_text
        
        # Apply corrections and expansions
        if auto_correct or expand_abbreviations:
            text = self._process_text(text, auto_correct, expand_abbreviations)
        
        # Type with human-like behavior
        self._type_human_like(text)
        
        return text
    
    def _process_text(self, text, auto_correct=True, expand_abbreviations=True):
        """Process text for corrections and expansions"""
        words = text.split()
        processed_words = []
        
        for word in words:
            # Clean word for comparison
            clean_word = re.sub(r'[^\w]', '', word.lower())
            
            # Auto-correct
            if auto_correct and clean_word in self.corrections:
                # Preserve original capitalization and punctuation
                corrected = self.corrections[clean_word]
                if word[0].isupper():
                    corrected = corrected.capitalize()
                # Replace the clean part but keep punctuation
                word = re.sub(re.escape(clean_word), corrected, word, flags=re.IGNORECASE)
            
            # Expand abbreviations
            if expand_abbreviations and clean_word in self.expansions:
                expanded = self.expansions[clean_word]
                if word[0].isupper():
                    expanded = expanded.capitalize()
                word = re.sub(re.escape(clean_word), expanded, word, flags=re.IGNORECASE)
            
            processed_words.append(word)
        
        return ' '.join(processed_words)
    
    def _type_human_like(self, text):
        """Type text with human-like patterns"""
        if not self.human_like:
            self.keyboard.type_text(text, delay=self.typing_speed)
            return
        
        i = 0
        while i < len(text):
            char = text[i]
            
            # Variable typing speed
            base_speed = self.typing_speed
            char_speed = base_speed
            
            # Slower for complex characters
            if char in '.,!?;:':
                char_speed = base_speed * 2
            elif char == ' ':
                char_speed = base_speed * 0.5
            elif char.isupper():
                char_speed = base_speed * 1.2
            
            # Random variation
            import random
            char_speed *= random.uniform(0.7, 1.3)
            
            # Type character
            self.keyboard.type_text(char, delay=0)
            
            # Much lower typo rate for better accuracy (2% chance)
            if random.random() < 0.02 and char.isalpha():
                # Make a typo
                wrong_char = chr(ord(char) + random.choice([-1, 1]))
                time.sleep(char_speed)
                self.keyboard.type_text(wrong_char, delay=0)
                
                # Pause (realizing mistake)
                time.sleep(char_speed * 2)
                
                # Backspace and correct
                self.keyboard.press_key('backspace')
                time.sleep(char_speed)
                self.keyboard.type_text(char, delay=0)
            
            time.sleep(char_speed)
            i += 1
    
    def complete_text(self, partial_text, context=""):
        """AI-powered text completion"""
        prompt = f"Complete this text naturally: '{partial_text}'"
        
        if context:
            prompt += f"\nContext: {context}"
        
        completion = self.ai_brain.generate_text(prompt, context=context)
        
        # Extract just the completion part
        if partial_text.lower() in completion.lower():
            start_idx = completion.lower().find(partial_text.lower()) + len(partial_text)
            completion = completion[start_idx:].strip()
        
        return completion
    
    def smart_format(self, text, format_type="auto"):
        """Apply smart formatting to text"""
        if format_type == "auto":
            # Detect format type based on content
            if '@' in text and '.' in text:
                format_type = "email"
            elif text.count('\n') > 2:
                format_type = "paragraph"
            elif any(word in text.lower() for word in ['dear', 'sincerely', 'regards']):
                format_type = "formal"
            else:
                format_type = "sentence"
        
        formatting_prompt = f"""
        Format this text as {format_type}:
        
        Text: {text}
        
        Apply appropriate:
        - Capitalization
        - Punctuation
        - Structure
        - Professional tone (if formal)
        
        Return only the formatted text.
        """
        
        formatted = self.ai_brain.generate_text(formatting_prompt, style="professional" if format_type == "formal" else "normal")
        return formatted
    
    def type_from_voice_command(self, voice_command):
        """Convert voice command to typed text"""
        understanding = self.ai_brain.understand_natural_command(voice_command)
        
        if 'intent' in understanding:
            intent = understanding['intent']
            
            if 'type' in intent.lower() or 'write' in intent.lower():
                # Extract what to type
                text_to_type = self._extract_text_from_command(voice_command)
                if text_to_type:
                    self.type_intelligently(text_to_type)
                    return text_to_type
            elif 'format' in intent.lower():
                # Apply formatting to selected text
                self.keyboard.hotkey('ctrl', 'a')  # Select all
                time.sleep(0.2)
                self.keyboard.hotkey('ctrl', 'c')  # Copy
                time.sleep(0.2)
                
                # This would need clipboard access to get the text
                # For now, return the command
                return "Formatting command received"
        
        return None
    
    def _extract_text_from_command(self, command):
        """Extract text content from voice command"""
        # Common patterns for extracting text from voice commands
        patterns = [
            r'type\s+"([^"]+)"',
            r"type\s+'([^']+)'",
            r'write\s+"([^"]+)"',
            r"write\s+'([^']+)'",
            r'say\s+"([^"]+)"',
            r"say\s+'([^']+)'",
            r'type\s+(.+)',
            r'write\s+(.+)',
            r'say\s+(.+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, command, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def suggest_improvements(self, text):
        """Suggest improvements for written text"""
        prompt = f"""
        Analyze this text and suggest improvements:
        
        Text: {text}
        
        Provide suggestions for:
        1. Grammar corrections
        2. Style improvements
        3. Clarity enhancements
        4. Tone adjustments
        
        Format as a JSON object with suggestions.
        """
        
        try:
            suggestions = self.ai_brain.generate_text(prompt, style="technical")
            return suggestions
        except Exception as e:
            return f"Error generating suggestions: {str(e)}"
    
    def auto_punctuate(self, text):
        """Add intelligent punctuation to text"""
        prompt = f"""
        Add proper punctuation to this text:
        
        Text: {text}
        
        Add appropriate:
        - Periods, commas, question marks, exclamation points
        - Capitalization
        - Maintain natural flow
        
        Return only the corrected text.
        """
        
        punctuated = self.ai_brain.generate_text(prompt, style="professional")
        return punctuated
    
    def set_typing_style(self, speed="normal", human_like=True):
        """Configure typing behavior"""
        speed_settings = {
            "slow": 0.1,
            "normal": 0.03,  # Slightly faster
            "fast": 0.01,
            "instant": 0.001,
            "accurate": 0.02  # New accurate mode
        }
        
        self.typing_speed = speed_settings.get(speed, 0.03)
        self.human_like = human_like
    
    def add_custom_correction(self, wrong, correct):
        """Add custom auto-correction"""
        self.corrections[wrong.lower()] = correct
    
    def add_custom_expansion(self, abbreviation, full_text):
        """Add custom text expansion"""
        self.expansions[abbreviation.lower()] = full_text
    
    def get_typing_stats(self):
        """Get current typing configuration"""
        return {
            "typing_speed": self.typing_speed,
            "human_like": self.human_like,
            "corrections_count": len(self.corrections),
            "expansions_count": len(self.expansions)
        }