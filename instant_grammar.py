#!/usr/bin/env python3
"""
Instant Grammar - Dynamic Text Rewriting Application
Monitors global text selection and rewrites text using OpenAI API
"""

import os
import sys
import time
import logging
import threading
import configparser
from typing import Optional

import keyboard
import pyperclip
import pyautogui
from openai import OpenAI
import tkinter as tk
from tkinter import messagebox, ttk

# Windows sound support
try:
    import winsound
    SOUND_AVAILABLE = True
except ImportError:
    SOUND_AVAILABLE = False


class InstantGrammar:
    """Main application class for instant text rewriting"""
    
    def __init__(self):
        """Initialize the application"""
        # Initialize config parser first
        self.config = configparser.ConfigParser()
        
        # Setup basic logging FIRST (before other components that might use it)
        self.setup_basic_logging()
        
        # Now load configuration (which uses logging)
        self.load_embedded_defaults()
        self.load_external_config()  # Override with external config if it exists
        
        # Setup final logging configuration with user settings
        self.setup_logging()
        
        # Initialize OpenAI client
        self.client = None
        self.setup_openai()
        
        # Application state
        self.is_running = False
        self.last_clipboard_content = ""
        self.processing = False
        self.original_clipboard = ""  # Store original clipboard content
        
        # GUI components
        self.root = None
        self.status_label = None
        self.api_key_entry = None
        self.api_key_var = None  # Will be created after root window
        self.save_button = None
        
        self.logger.info("InstantGrammar initialized")
    
    def load_embedded_defaults(self):
        """Load default configuration embedded in the application"""
        # These defaults are built into the executable - no external file needed
        default_config_text = """[API]
openai_api_key = YOUR_OPENAI_API_KEY_HERE
model = gpt-4o

[HOTKEYS]
trigger_key = ctrl+shift+r

[PROMPTS]
default_prompt = Please re-write the following text to fix any typos or grammatical errors. Do not change anything else including the structure or flow of the text. Do not add any em dashes or '-' anywhere.:

[SETTINGS]
auto_replace = true
show_notifications = true
debug_mode = false
play_sound = true
"""
        
        # Load defaults into config parser
        from io import StringIO
        self.config.read_string(default_config_text)
        self.logger.info("Loaded embedded default configuration")
    
    def get_config_path(self):
        """Get the correct path for config.ini whether running as script or executable"""
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            application_path = os.path.dirname(sys.executable)
        else:
            # Running as Python script
            application_path = os.path.dirname(os.path.abspath(__file__))
        
        return os.path.join(application_path, 'config.ini')
    
    def load_external_config(self):
        """Load external config.ini if it exists (optional override)"""
        config_path = self.get_config_path()
        
        if os.path.exists(config_path):
            try:
                self.config.read(config_path)
                self.logger.info(f"Loaded external config from: {config_path}")
            except Exception as e:
                self.logger.warning(f"Could not load external config: {e}")
        else:
            self.logger.info("No external config file found - using embedded defaults")
        
        # Check if API key is configured (don't exit if missing - we'll handle in GUI)
        self.api_key_configured = bool(self.config.get('API', 'openai_api_key', fallback='').strip() and 
                                     self.config.get('API', 'openai_api_key', fallback='') != 'YOUR_OPENAI_API_KEY_HERE')
    
    def save_config_to_file(self):
        """Save current config to external file (only when user makes changes)"""
        config_path = self.get_config_path()
        
        try:
            with open(config_path, 'w') as f:
                self.config.write(f)
            self.logger.info(f"Saved config to: {config_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to save config: {e}")
            return False
    
    def setup_openai(self, api_key=None):
        """Initialize OpenAI client"""
        if not api_key:
            api_key = self.config.get('API', 'openai_api_key', fallback='')
        
        if api_key and api_key != 'YOUR_OPENAI_API_KEY_HERE':
            try:
                self.client = OpenAI(api_key=api_key)
                self.logger.info("OpenAI client initialized successfully")
                return True
            except Exception as e:
                self.logger.error(f"Failed to initialize OpenAI client: {e}")
                if hasattr(self, 'root') and self.root:
                    messagebox.showerror("API Error", f"Failed to initialize OpenAI: {e}")
                return False
        else:
            self.logger.warning("OpenAI API key not configured")
            return False
    
    def setup_basic_logging(self):
        """Setup basic logging before configuration is loaded"""
        # Get log file path (same directory as executable/script)
        if getattr(sys, 'frozen', False):
            log_path = os.path.join(os.path.dirname(sys.executable), 'instant_grammar.log')
        else:
            log_path = 'instant_grammar.log'
        
        logging.basicConfig(
            level=logging.INFO,  # Use INFO as default
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_path),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info("Basic logging initialized")
    
    def setup_logging(self):
        """Setup final logging configuration with user settings"""
        log_level = logging.DEBUG if self.config.getboolean('SETTINGS', 'debug_mode', fallback=False) else logging.INFO
        
        # Update the logging level if needed (basic logging is already set up)
        if self.logger:
            self.logger.setLevel(log_level)
            # Also update the root logger level
            logging.getLogger().setLevel(log_level)
            self.logger.info(f"Logging level updated to: {logging.getLevelName(log_level)}")
        else:
            # Fallback: setup logging if somehow basic logging failed
            if getattr(sys, 'frozen', False):
                log_path = os.path.join(os.path.dirname(sys.executable), 'instant_grammar.log')
            else:
                log_path = 'instant_grammar.log'
            
            logging.basicConfig(
                level=log_level,
                format='%(asctime)s - %(levelname)s - %(message)s',
                handlers=[
                    logging.FileHandler(log_path),
                    logging.StreamHandler()
                ]
            )
            self.logger = logging.getLogger(__name__)
    
    def rewrite_text_with_openai(self, text: str) -> Optional[str]:
        """Send text to OpenAI for rewriting"""
        if not self.client:
            self.logger.error("OpenAI client not initialized - API key may not be configured")
            self.update_status("Please configure API key first")
            return None
        
        try:
            prompt = self.config.get('PROMPTS', 'default_prompt', fallback='')
            model = self.config.get('API', 'model', fallback='gpt-4o')
            
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that improves text grammar and clarity."},
                    {"role": "user", "content": f"{prompt}\n\n{text}"}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            rewritten_text = response.choices[0].message.content.strip()
            self.logger.info(f"Text rewritten successfully. Original length: {len(text)}, New length: {len(rewritten_text)}")
            return rewritten_text
            
        except Exception as e:
            self.logger.error(f"OpenAI API error: {e}")
            if self.config.getboolean('SETTINGS', 'show_notifications', fallback=True):
                messagebox.showerror("API Error", f"Failed to rewrite text: {e}")
            return None
    
    def get_selected_text(self) -> Optional[str]:
        """Get currently selected text by simulating Ctrl+C"""
        try:
            # Store current clipboard content
            original_clipboard = ""
            try:
                original_clipboard = pyperclip.paste()
            except Exception:
                pass  # Ignore clipboard errors
            
            # Clear clipboard and wait
            pyperclip.copy("")
            time.sleep(0.05)
            
            # Copy selected text with longer delay
            pyautogui.hotkey('ctrl', 'c')
            time.sleep(0.15)  # Reasonable delay for copy operation
            
            # Get copied text
            selected_text = ""
            try:
                selected_text = pyperclip.paste()
            except Exception as e:
                self.logger.error(f"Failed to read from clipboard: {e}")
                return None
            
            # Check if we got new text
            if not selected_text or selected_text.strip() == "":
                self.logger.warning("Clipboard is empty after copy operation")
                # Restore original clipboard
                try:
                    pyperclip.copy(original_clipboard)
                except Exception:
                    pass
                return None
            
            # Check if it's the same as what was there before (no selection)
            if selected_text == original_clipboard:
                self.logger.warning("No new text was copied (same as original clipboard)")
                return None
            
            self.logger.info(f"Successfully captured selected text ({len(selected_text)} chars): '{selected_text[:50]}{'...' if len(selected_text) > 50 else ''}'")
            
            # Important: Store the original clipboard content for later restoration
            self.original_clipboard = original_clipboard
            
            return selected_text
            
        except Exception as e:
            self.logger.error(f"Error getting selected text: {e}")
            return None
    

    
    def play_success_sound(self):
        """Play a sound notification when text is successfully amended"""
        try:
            # Check if sound is enabled in config
            if not self.config.getboolean('SETTINGS', 'play_sound', fallback=True):
                return
                
            if SOUND_AVAILABLE:
                # Play Windows notification sound
                winsound.MessageBeep(winsound.MB_OK)
                self.logger.debug("Success sound played")
            else:
                self.logger.debug("Sound not available on this system")
        except Exception as e:
            self.logger.error(f"Error playing sound: {e}")
    
    def process_text_rewrite(self):
        """Main text processing workflow"""
        if self.processing:
            self.logger.warning("Already processing text, ignoring trigger")
            return
        
        self.processing = True
        self.update_status("Processing...")
        
        try:
            self.logger.info("Hotkey triggered - attempting to get selected text")
            
            # Add a small delay to ensure the hotkey doesn't interfere
            time.sleep(0.1)
            
            # Get selected text - this will copy it to clipboard
            selected_text = self.get_selected_text()
            
            if not selected_text:
                self.logger.warning("No text selected with Ctrl+C method")
                
                # Try alternative method: select current word/sentence
                self.logger.info("Trying alternative text selection methods...")
                
                # Method 1: Try to select current word
                pyautogui.doubleClick()
                time.sleep(0.1)
                alternative_text = self.get_selected_text()
                
                if not alternative_text:
                    # Method 2: Try Ctrl+Shift+Right to select words
                    pyautogui.hotkey('ctrl', 'shift', 'right')
                    pyautogui.hotkey('ctrl', 'shift', 'right')
                    pyautogui.hotkey('ctrl', 'shift', 'right')
                    time.sleep(0.1)
                    alternative_text = self.get_selected_text()
                
                if alternative_text:
                    selected_text = alternative_text
                    self.logger.info(f"Alternative selection successful: '{selected_text[:50]}...'")
                else:
                    self.update_status("No text selected - Try selecting text first, then press hotkey")
                    return
            
            if len(selected_text.strip()) < 3:
                self.logger.warning(f"Selected text too short: '{selected_text}'")
                self.update_status("Text too short (minimum 3 characters)")
                return
            
            self.logger.info(f"Processing selected text ({len(selected_text)} chars): '{selected_text[:100]}{'...' if len(selected_text) > 100 else ''}'")
            
            # Rewrite text using OpenAI
            rewritten_text = self.rewrite_text_with_openai(selected_text)
            
            if rewritten_text and rewritten_text.strip() != selected_text.strip():
                if self.config.getboolean('SETTINGS', 'auto_replace', fallback=True):
                    self.logger.info("Attempting to replace selected text directly")
                    
                    # Simple approach: The text was just selected and copied
                    # In many applications, we can immediately paste to replace it
                    
                    # Step 1: Try direct paste (works if selection is still active)
                    pyperclip.copy(rewritten_text)
                    time.sleep(0.05)
                    
                    # Try pasting directly - this should replace the selected text
                    pyautogui.hotkey('ctrl', 'v')
                    time.sleep(0.1)
                    
                    self.update_status("Text rewritten successfully") 
                    self.logger.info("Direct text replacement completed")
                    
                    # Play success sound
                    self.play_success_sound()
                    
                    if self.config.getboolean('SETTINGS', 'show_notifications', fallback=True):
                        self.show_notification("Text rewritten successfully!")
                else:
                    # Just copy to clipboard for manual pasting
                    pyperclip.copy(rewritten_text)
                    self.update_status("Rewritten text copied to clipboard")
                    self.logger.info("Rewritten text copied to clipboard for manual pasting")
                    self.play_success_sound()
            else:
                self.update_status("No changes needed")
                self.logger.info("OpenAI returned same text or no improvements needed")
                
        except Exception as e:
            self.logger.error(f"Error in text processing: {e}")
            self.update_status(f"Error: {str(e)}")
            
        finally:
            self.processing = False
            
            # Restore original clipboard if we have it
            if hasattr(self, 'original_clipboard') and self.original_clipboard:
                try:
                    pyperclip.copy(self.original_clipboard)
                    self.logger.debug("Restored original clipboard content")
                except Exception:
                    pass
            
            # Reset status after a delay
            threading.Timer(3.0, lambda: self.update_status("Ready")).start()
    
    def setup_hotkeys(self):
        """Setup global hotkeys"""
        trigger_key = self.config.get('HOTKEYS', 'trigger_key', fallback='ctrl+shift+r')
        
        try:
            keyboard.add_hotkey(trigger_key, self.process_text_rewrite)
            self.logger.info(f"Hotkey registered: {trigger_key}")
            
        except Exception as e:
            self.logger.error(f"Failed to register hotkey {trigger_key}: {e}")
            messagebox.showerror("Hotkey Error", f"Failed to register hotkey {trigger_key}: {e}")
    
    def create_gui(self):
        """Create the GUI interface"""
        self.root = tk.Tk()
        self.root.title("Instant Grammar")
        self.root.geometry("420x600")
        
        # Now that root exists, create the StringVar
        self.api_key_var = tk.StringVar(value="")
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Instant Grammar", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # API Key Input Section
        api_frame = ttk.LabelFrame(main_frame, text="OpenAI API Configuration", padding="10")
        api_frame.grid(row=1, column=0, columnspan=2, pady=(10, 20), sticky=(tk.W, tk.E), padx=(0, 0))
        
        ttk.Label(api_frame, text="API Key:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # API Key entry field (password style)
        self.api_key_entry = ttk.Entry(api_frame, textvariable=self.api_key_var, 
                                     show="*", width=50, font=("Consolas", 9))
        self.api_key_entry.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 5))
        
        # Pre-fill with existing key if available
        existing_key = self.config.get('API', 'openai_api_key', fallback='')
        if existing_key and existing_key != 'YOUR_OPENAI_API_KEY_HERE':
            self.api_key_var.set(existing_key)
        
        # Buttons for API key management
        api_button_frame = ttk.Frame(api_frame)
        api_button_frame.grid(row=2, column=0, columnspan=2, pady=(5, 0))
        
        self.save_button = ttk.Button(api_button_frame, text="Save & Test", command=self.save_and_test_api_key)
        self.save_button.pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(api_button_frame, text="Show/Hide", command=self.toggle_api_key_visibility).pack(side=tk.LEFT)
        
        api_frame.columnconfigure(0, weight=1)
        
        # Status
        ttk.Label(main_frame, text="Status:").grid(row=2, column=0, sticky=tk.W)
        self.status_label = ttk.Label(main_frame, text="Enter API key and click 'Save & Test'", foreground="orange")
        self.status_label.grid(row=2, column=1, sticky=tk.W, padx=(10, 0))
        
        # Configuration info
        ttk.Label(main_frame, text="Hotkey:").grid(row=3, column=0, sticky=tk.W, pady=(10, 0))
        hotkey_label = ttk.Label(main_frame, text=self.config.get('HOTKEYS', 'trigger_key', fallback='ctrl+shift+r'))
        hotkey_label.grid(row=3, column=1, sticky=tk.W, padx=(10, 0), pady=(10, 0))
        
        ttk.Label(main_frame, text="Model:").grid(row=4, column=0, sticky=tk.W)
        model_label = ttk.Label(main_frame, text=self.config.get('API', 'model', fallback='gpt-4o'))
        model_label.grid(row=4, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(main_frame, text="Sound:").grid(row=5, column=0, sticky=tk.W)
        sound_status = "Enabled" if self.config.getboolean('SETTINGS', 'play_sound', fallback=True) else "Disabled"
        sound_label = ttk.Label(main_frame, text=sound_status)
        sound_label.grid(row=5, column=1, sticky=tk.W, padx=(10, 0))
        
        # Disclaimer
        disclaimer_frame = ttk.Frame(main_frame, relief="ridge", padding="10")
        disclaimer_frame.grid(row=6, column=0, columnspan=2, pady=(20, 10), sticky=(tk.W, tk.E))
        
        disclaimer_title = ttk.Label(disclaimer_frame, text="⚠️ IMPORTANT DISCLAIMER", 
                                   font=("Arial", 10, "bold"), foreground="red")
        disclaimer_title.pack(anchor=tk.W)
        
        disclaimer_text = "This application works best with ONE PARAGRAPH at a time. For optimal results, select individual sentences or single paragraphs rather than large blocks of text."
        disclaimer_label = ttk.Label(disclaimer_frame, text=disclaimer_text, 
                                   justify=tk.LEFT, wraplength=350, foreground="darkred")
        disclaimer_label.pack(anchor=tk.W, pady=(5, 0))
        
        # Instructions
        instructions = """
Instructions:
1. Select text in any application
2. Press Ctrl+Shift+R (or your configured hotkey)
3. The text will be automatically rewritten
4. Keep this window open for the app to work

The app runs in the background and works globally across all Windows applications.
        """
        
        instructions_label = ttk.Label(main_frame, text=instructions.strip(), justify=tk.LEFT, wraplength=350)
        instructions_label.grid(row=7, column=0, columnspan=2, pady=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=8, column=0, columnspan=2, pady=(20, 0))
        
        ttk.Button(button_frame, text="Exit", command=self.stop_application).pack(side=tk.LEFT)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def update_status(self, status: str):
        """Update status label"""
        if self.status_label:
            self.status_label.config(text=status)
            self.root.update_idletasks()
    
    def show_notification(self, message: str):
        """Show notification message"""
        # You could implement system notifications here
        # For now, just log it
        self.logger.info(f"Notification: {message}")
    
    def save_and_test_api_key(self):
        """Save the API key to config and test the connection"""
        if not self.api_key_var:
            self.logger.error("API key variable not initialized")
            return
        api_key = self.api_key_var.get().strip()
        
        if not api_key:
            messagebox.showerror("Error", "Please enter an API key")
            return
        
        if not api_key.startswith('sk-'):
            messagebox.showerror("Error", "OpenAI API keys should start with 'sk-'")
            return
        
        # Test the API key first
        self.update_status("Testing API key...")
        
        # Try to initialize OpenAI with the new key
        if self.setup_openai(api_key):
            # Test with a simple request
            try:
                response = self.client.chat.completions.create(
                    model=self.config.get('API', 'model', fallback='gpt-4o'),
                    messages=[{"role": "user", "content": "Say 'API key valid'"}],
                    max_tokens=10
                )
                
                # API key works, save it to config
                self.config.set('API', 'openai_api_key', api_key)
                self.save_config_to_file()
                
                self.api_key_configured = True
                self.update_status("Ready - API key saved and validated")
                
                result_text = response.choices[0].message.content.strip()
                messagebox.showinfo("Success", f"API key saved and validated!\nResponse: {result_text}")
                self.logger.info("API key saved and validated successfully")
                
            except Exception as e:
                self.update_status("API key test failed")
                messagebox.showerror("Error", f"API test failed: {e}")
                self.logger.error(f"API key test failed: {e}")
        else:
            self.update_status("Invalid API key")
            messagebox.showerror("Error", "Failed to initialize OpenAI client with provided key")
    
    def toggle_api_key_visibility(self):
        """Toggle between showing and hiding the API key"""
        if not self.api_key_entry:
            return
        if self.api_key_entry['show'] == '*':
            self.api_key_entry['show'] = ''
        else:
            self.api_key_entry['show'] = '*'
    
    def test_connection(self):
        """Test OpenAI API connection"""
        if not self.client:
            messagebox.showerror("Error", "OpenAI client not initialized. Check your API key.")
            return
        
        try:
            # Test with a simple prompt
            response = self.client.chat.completions.create(
                model=self.config.get('API', 'model', fallback='gpt-4o'),
                messages=[{"role": "user", "content": "Say 'Connection test successful'"}],
                max_tokens=10
            )
            
            result_text = response.choices[0].message.content.strip()
            messagebox.showinfo("Success", f"OpenAI API connection successful!\nResponse: {result_text}")
            self.logger.info(f"API connection test successful: {result_text}")
            
        except Exception as e:
            messagebox.showerror("Error", f"API connection failed: {e}")
            self.logger.error(f"API connection test failed: {e}")
    
    def start_application(self):
        """Start the main application"""
        self.is_running = True
        
        # Setup hotkeys
        self.setup_hotkeys()
        
        # Create and show GUI
        self.create_gui()
        
        # Update initial status based on API key configuration
        if self.api_key_configured:
            self.update_status("Ready")
        else:
            self.update_status("Enter API key and click 'Save & Test'")
        
        self.logger.info("Application started successfully")
        
        # Start GUI main loop
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            self.stop_application()
    
    def stop_application(self):
        """Stop the application"""
        self.is_running = False
        
        try:
            # Remove hotkeys
            keyboard.unhook_all()
            
            # Close GUI
            if self.root:
                self.root.quit()
                self.root.destroy()
            
            self.logger.info("Application stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping application: {e}")
        
        sys.exit(0)


def main():
    """Main entry point"""
    try:
        app = InstantGrammar()
        app.start_application()
        
    except KeyboardInterrupt:
        print("\nApplication interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()