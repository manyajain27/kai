import cv2
import numpy as np
import pyautogui
from PIL import Image
import time
import os
from datetime import datetime

class ScreenController:
    def __init__(self):
        self.screen_width, self.screen_height = pyautogui.size()
        pyautogui.FAILSAFE = True
    
    def take_screenshot(self, region=None, filename=None):
        """Take screenshot of entire screen or specific region"""
        if region:
            screenshot = pyautogui.screenshot(region=region)
        else:
            screenshot = pyautogui.screenshot()
        
        if filename:
            screenshot.save(filename)
            return filename
        
        return screenshot
    
    def screenshot_to_numpy(self, region=None):
        """Take screenshot and convert to numpy array"""
        screenshot = self.take_screenshot(region=region)
        return np.array(screenshot)
    
    def find_image_on_screen(self, template_path, confidence=0.8, region=None):
        """Find template image on screen using OpenCV template matching"""
        screenshot = self.screenshot_to_numpy(region=region)
        template = cv2.imread(template_path)
        
        if template is None:
            raise ValueError(f"Could not load template image: {template_path}")
        
        screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_RGB2GRAY)
        template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
        
        result = cv2.matchTemplate(screenshot_gray, template_gray, cv2.TM_CCOEFF_NORMED)
        locations = np.where(result >= confidence)
        
        matches = []
        for pt in zip(*locations[::-1]):
            matches.append({
                'x': pt[0],
                'y': pt[1],
                'width': template.shape[1],
                'height': template.shape[0],
                'confidence': result[pt[1], pt[0]]
            })
        
        return matches
    
    def wait_for_image(self, template_path, timeout=10, confidence=0.8, region=None):
        """Wait for image to appear on screen"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            matches = self.find_image_on_screen(template_path, confidence, region)
            if matches:
                return matches[0]
            time.sleep(0.5)
        
        return None
    
    def click_on_image(self, template_path, confidence=0.8, offset=(0, 0), region=None):
        """Find and click on image"""
        matches = self.find_image_on_screen(template_path, confidence, region)
        
        if matches:
            match = matches[0]
            click_x = match['x'] + match['width'] // 2 + offset[0]
            click_y = match['y'] + match['height'] // 2 + offset[1]
            pyautogui.click(click_x, click_y)
            return True
        
        return False
    
    def find_text_on_screen(self, text, region=None):
        """Find text on screen using OCR (requires pytesseract)"""
        try:
            import pytesseract
        except ImportError:
            raise ImportError("pytesseract is required for OCR functionality")
        
        screenshot = self.take_screenshot(region=region)
        extracted_text = pytesseract.image_to_string(screenshot)
        
        if text.lower() in extracted_text.lower():
            data = pytesseract.image_to_data(screenshot, output_type=pytesseract.Output.DICT)
            
            for i, word in enumerate(data['text']):
                if text.lower() in word.lower():
                    x = data['left'][i]
                    y = data['top'][i]
                    width = data['width'][i]
                    height = data['height'][i]
                    
                    return {
                        'x': x,
                        'y': y,
                        'width': width,
                        'height': height,
                        'text': word
                    }
        
        return None
    
    def get_pixel_color(self, x, y):
        """Get color of pixel at coordinates"""
        screenshot = pyautogui.screenshot()
        return screenshot.getpixel((x, y))
    
    def find_color_on_screen(self, target_color, tolerance=10, region=None):
        """Find pixels matching target color within tolerance"""
        screenshot = self.screenshot_to_numpy(region=region)
        
        if region:
            offset_x, offset_y = region[0], region[1]
        else:
            offset_x, offset_y = 0, 0
        
        target_color = np.array(target_color)
        matches = []
        
        for y in range(screenshot.shape[0]):
            for x in range(screenshot.shape[1]):
                pixel_color = screenshot[y, x]
                if np.linalg.norm(pixel_color - target_color) <= tolerance:
                    matches.append((x + offset_x, y + offset_y))
        
        return matches
    
    def monitor_screen_changes(self, region=None, threshold=1000):
        """Monitor screen for changes"""
        previous_screenshot = self.screenshot_to_numpy(region=region)
        
        while True:
            time.sleep(0.5)
            current_screenshot = self.screenshot_to_numpy(region=region)
            
            diff = cv2.absdiff(previous_screenshot, current_screenshot)
            diff_sum = np.sum(diff)
            
            if diff_sum > threshold:
                return True, current_screenshot
            
            previous_screenshot = current_screenshot
    
    def record_screen(self, filename, duration=10, fps=10, region=None):
        """Record screen activity"""
        fourcc = cv2.VideoWriter_fourcc(*'XVID')
        
        if region:
            width, height = region[2], region[3]
        else:
            width, height = self.screen_width, self.screen_height
        
        out = cv2.VideoWriter(filename, fourcc, fps, (width, height))
        
        start_time = time.time()
        while time.time() - start_time < duration:
            screenshot = self.screenshot_to_numpy(region=region)
            screenshot_bgr = cv2.cvtColor(screenshot, cv2.COLOR_RGB2BGR)
            out.write(screenshot_bgr)
            time.sleep(1/fps)
        
        out.release()
    
    def save_screenshot_with_timestamp(self, directory="screenshots", prefix="screen"):
        """Save screenshot with timestamp"""
        if not os.path.exists(directory):
            os.makedirs(directory)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{prefix}_{timestamp}.png"
        filepath = os.path.join(directory, filename)
        
        return self.take_screenshot(filename=filepath)
    
    def compare_images(self, image1_path, image2_path, threshold=0.9):
        """Compare two images for similarity"""
        img1 = cv2.imread(image1_path, cv2.IMREAD_GRAYSCALE)
        img2 = cv2.imread(image2_path, cv2.IMREAD_GRAYSCALE)
        
        if img1 is None or img2 is None:
            return False
        
        if img1.shape != img2.shape:
            img2 = cv2.resize(img2, (img1.shape[1], img1.shape[0]))
        
        result = cv2.matchTemplate(img1, img2, cv2.TM_CCOEFF_NORMED)
        max_val = np.max(result)
        
        return max_val >= threshold
    
    def detect_changes_in_region(self, region, callback=None, poll_interval=0.5):
        """Monitor specific region for changes and call callback"""
        previous_screenshot = self.screenshot_to_numpy(region=region)
        
        while True:
            time.sleep(poll_interval)
            current_screenshot = self.screenshot_to_numpy(region=region)
            
            if not np.array_equal(previous_screenshot, current_screenshot):
                if callback:
                    callback(current_screenshot, previous_screenshot)
                else:
                    print(f"Change detected in region {region}")
                
                previous_screenshot = current_screenshot
    
    def get_dominant_color(self, region=None):
        """Get dominant color in screen region"""
        screenshot = self.screenshot_to_numpy(region=region)
        
        pixels = screenshot.reshape((-1, 3))
        pixels = np.float32(pixels)
        
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0)
        k = 5
        _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        centers = np.uint8(centers)
        dominant_color = centers[0]
        
        return tuple(dominant_color)
    
    def create_region_mask(self, regions):
        """Create a mask for multiple regions"""
        mask = np.zeros((self.screen_height, self.screen_width), dtype=np.uint8)
        
        for region in regions:
            x, y, width, height = region
            mask[y:y+height, x:x+width] = 255
        
        return mask