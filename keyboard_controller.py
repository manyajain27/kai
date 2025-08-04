import time
from pynput import keyboard
from pynput.keyboard import Key, Listener
import pyautogui

class KeyboardController:
    def __init__(self):
        self.is_listening = False
        self.listener = None
        
    def type_text(self, text, delay=0.01):
        """Type text with specified delay between characters"""
        for char in text:
            pyautogui.write(char)
            time.sleep(delay)
    
    def press_key(self, key):
        """Press a single key"""
        pyautogui.press(key)
    
    def press_keys(self, keys):
        """Press multiple keys simultaneously (hotkey)"""
        pyautogui.hotkey(*keys)
    
    def press_and_hold(self, key, hold_time=1.0):
        """Press and hold a key for specified time"""
        pyautogui.keyDown(key)
        time.sleep(hold_time)
        pyautogui.keyUp(key)
    
    def send_special_key(self, key_name):
        """Send special keys like enter, tab, backspace, etc."""
        special_keys = {
            'enter': 'enter',
            'tab': 'tab',
            'space': 'space',
            'backspace': 'backspace',
            'delete': 'delete',
            'escape': 'escape',
            'up': 'up',
            'down': 'down',
            'left': 'left',
            'right': 'right',
            'home': 'home',
            'end': 'end',
            'pageup': 'pageup',
            'pagedown': 'pagedown',
            'f1': 'f1', 'f2': 'f2', 'f3': 'f3', 'f4': 'f4',
            'f5': 'f5', 'f6': 'f6', 'f7': 'f7', 'f8': 'f8',
            'f9': 'f9', 'f10': 'f10', 'f11': 'f11', 'f12': 'f12'
        }
        
        if key_name.lower() in special_keys:
            pyautogui.press(special_keys[key_name.lower()])
        else:
            raise ValueError(f"Unknown special key: {key_name}")
    
    def copy_text(self):
        """Copy selected text"""
        pyautogui.hotkey('ctrl', 'c')
        time.sleep(0.1)
    
    def paste_text(self):
        """Paste text from clipboard"""
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(0.1)
    
    def select_all(self):
        """Select all text"""
        pyautogui.hotkey('ctrl', 'a')
    
    def undo(self):
        """Undo last action"""
        pyautogui.hotkey('ctrl', 'z')
    
    def redo(self):
        """Redo last action"""
        pyautogui.hotkey('ctrl', 'y')
    
    def save(self):
        """Save current document"""
        pyautogui.hotkey('ctrl', 's')
    
    def open_file(self):
        """Open file dialog"""
        pyautogui.hotkey('ctrl', 'o')
    
    def new_file(self):
        """Create new file"""
        pyautogui.hotkey('ctrl', 'n')
    
    def close_window(self):
        """Close current window"""
        pyautogui.hotkey('alt', 'f4')
    
    def minimize_window(self):
        """Minimize current window"""
        pyautogui.hotkey('win', 'down')
    
    def maximize_window(self):
        """Maximize current window"""
        pyautogui.hotkey('win', 'up')
    
    def switch_window(self):
        """Switch between windows"""
        pyautogui.hotkey('alt', 'tab')
    
    def start_listening(self, on_press_callback=None, on_release_callback=None):
        """Start listening for keyboard events"""
        if self.is_listening:
            return
        
        def default_on_press(key):
            try:
                print(f'Key pressed: {key.char}')
            except AttributeError:
                print(f'Special key pressed: {key}')
        
        def default_on_release(key):
            try:
                print(f'Key released: {key.char}')
            except AttributeError:
                print(f'Special key released: {key}')
            
            if key == Key.esc:
                return False
        
        self.listener = Listener(
            on_press=on_press_callback or default_on_press,
            on_release=on_release_callback or default_on_release
        )
        
        self.listener.start()
        self.is_listening = True
    
    def stop_listening(self):
        """Stop listening for keyboard events"""
        if self.listener:
            self.listener.stop()
            self.is_listening = False