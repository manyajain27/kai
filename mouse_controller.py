import time
import pyautogui
from pynput import mouse
from pynput.mouse import Button, Listener
import math

class MouseController:
    def __init__(self):
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.01
        self.is_listening = False
        self.listener = None
        self.screen_width, self.screen_height = pyautogui.size()
    
    def move_to(self, x, y, duration=0.5):
        """Move mouse to specific coordinates"""
        pyautogui.moveTo(x, y, duration=duration)
    
    def move_relative(self, dx, dy, duration=0.5):
        """Move mouse relative to current position"""
        pyautogui.moveRel(dx, dy, duration=duration)
    
    def get_position(self):
        """Get current mouse position"""
        return pyautogui.position()
    
    def click(self, x=None, y=None, button='left', clicks=1, interval=0.0):
        """Click at position or current position"""
        if x is not None and y is not None:
            pyautogui.click(x, y, clicks=clicks, interval=interval, button=button)
        else:
            pyautogui.click(clicks=clicks, interval=interval, button=button)
    
    def double_click(self, x=None, y=None):
        """Double click at position or current position"""
        if x is not None and y is not None:
            pyautogui.doubleClick(x, y)
        else:
            pyautogui.doubleClick()
    
    def right_click(self, x=None, y=None):
        """Right click at position or current position"""
        if x is not None and y is not None:
            pyautogui.rightClick(x, y)
        else:
            pyautogui.rightClick()
    
    def middle_click(self, x=None, y=None):
        """Middle click at position or current position"""
        if x is not None and y is not None:
            pyautogui.middleClick(x, y)
        else:
            pyautogui.middleClick()
    
    def drag_to(self, x, y, duration=1.0, button='left'):
        """Drag from current position to target position"""
        pyautogui.dragTo(x, y, duration=duration, button=button)
    
    def drag_relative(self, dx, dy, duration=1.0, button='left'):
        """Drag relative to current position"""
        pyautogui.dragRel(dx, dy, duration=duration, button=button)
    
    def scroll(self, clicks, x=None, y=None):
        """Scroll at position (positive for up, negative for down)"""
        if x is not None and y is not None:
            pyautogui.scroll(clicks, x, y)
        else:
            pyautogui.scroll(clicks)
    
    def scroll_up(self, clicks=3, x=None, y=None):
        """Scroll up"""
        self.scroll(clicks, x, y)
    
    def scroll_down(self, clicks=3, x=None, y=None):
        """Scroll down"""
        self.scroll(-clicks, x, y)
    
    def mouse_down(self, x=None, y=None, button='left'):
        """Press mouse button down"""
        if x is not None and y is not None:
            pyautogui.mouseDown(x, y, button=button)
        else:
            pyautogui.mouseDown(button=button)
    
    def mouse_up(self, x=None, y=None, button='left'):
        """Release mouse button"""
        if x is not None and y is not None:
            pyautogui.mouseUp(x, y, button=button)
        else:
            pyautogui.mouseUp(button=button)
    
    def is_mouse_over(self, x, y, tolerance=5):
        """Check if mouse is over specific coordinates within tolerance"""
        current_x, current_y = self.get_position()
        return (abs(current_x - x) <= tolerance and 
                abs(current_y - y) <= tolerance)
    
    def move_in_circle(self, center_x, center_y, radius, steps=36, duration=2.0):
        """Move mouse in a circle"""
        step_duration = duration / steps
        for i in range(steps + 1):
            angle = 2 * math.pi * i / steps
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            self.move_to(x, y, duration=step_duration)
    
    def move_in_square(self, top_left_x, top_left_y, width, height, duration=2.0):
        """Move mouse in a square pattern"""
        points = [
            (top_left_x, top_left_y),
            (top_left_x + width, top_left_y),
            (top_left_x + width, top_left_y + height),
            (top_left_x, top_left_y + height),
            (top_left_x, top_left_y)
        ]
        
        step_duration = duration / len(points)
        for x, y in points:
            self.move_to(x, y, duration=step_duration)
    
    def click_and_drag(self, start_x, start_y, end_x, end_y, duration=1.0):
        """Click and drag from start to end position"""
        self.move_to(start_x, start_y)
        self.mouse_down()
        time.sleep(0.1)
        self.move_to(end_x, end_y, duration=duration)
        self.mouse_up()
    
    def select_text_by_drag(self, start_x, start_y, end_x, end_y):
        """Select text by dragging"""
        self.click_and_drag(start_x, start_y, end_x, end_y)
    
    def get_screen_dimensions(self):
        """Get screen dimensions"""
        return self.screen_width, self.screen_height
    
    def move_to_center(self):
        """Move mouse to center of screen"""
        center_x = self.screen_width // 2
        center_y = self.screen_height // 2
        self.move_to(center_x, center_y)
    
    def move_to_corner(self, corner='top-left'):
        """Move mouse to screen corner"""
        corners = {
            'top-left': (0, 0),
            'top-right': (self.screen_width - 1, 0),
            'bottom-left': (0, self.screen_height - 1),
            'bottom-right': (self.screen_width - 1, self.screen_height - 1)
        }
        
        if corner in corners:
            x, y = corners[corner]
            self.move_to(x, y)
        else:
            raise ValueError(f"Unknown corner: {corner}")
    
    def start_listening(self, on_move_callback=None, on_click_callback=None, on_scroll_callback=None):
        """Start listening for mouse events"""
        if self.is_listening:
            return
        
        def default_on_move(x, y):
            print(f'Mouse moved to ({x}, {y})')
        
        def default_on_click(x, y, button, pressed):
            action = 'pressed' if pressed else 'released'
            print(f'Mouse {button} {action} at ({x}, {y})')
        
        def default_on_scroll(x, y, dx, dy):
            print(f'Mouse scrolled at ({x}, {y}) with delta ({dx}, {dy})')
        
        self.listener = Listener(
            on_move=on_move_callback or default_on_move,
            on_click=on_click_callback or default_on_click,
            on_scroll=on_scroll_callback or default_on_scroll
        )
        
        self.listener.start()
        self.is_listening = True
    
    def stop_listening(self):
        """Stop listening for mouse events"""
        if self.listener:
            self.listener.stop()
            self.is_listening = False
    
    def smooth_move_to(self, target_x, target_y, steps=50):
        """Move mouse smoothly to target position"""
        current_x, current_y = self.get_position()
        
        for i in range(steps + 1):
            progress = i / steps
            x = current_x + (target_x - current_x) * progress
            y = current_y + (target_y - current_y) * progress
            pyautogui.moveTo(int(x), int(y), duration=0.01)
            time.sleep(0.01)