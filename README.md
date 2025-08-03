# Instant Grammar

A Windows application that dynamically rewrites text using OpenAI's language models. Select text anywhere in Windows, press a hotkey, and watch it get automatically rewritten for better grammar and clarity.

> **⚠️ Note**: This application sends your selected text to OpenAI's servers for processing. Please review OpenAI's privacy policy and ensure you're comfortable with this before using the application with sensitive information.

## Features

- **Global Text Selection**: Works across all Windows applications
- **Hotkey Activation**: Configurable hotkey (default: Ctrl+Shift+R)
- **OpenAI Integration**: Uses GPT models for intelligent text rewriting
- **Smart Text Replacement**: Precise text replacement that avoids over-selection
- **Audio Feedback**: Plays notification sound when text is successfully rewritten
- **Simple GUI**: Easy-to-use interface for monitoring and configuration
- **Configurable Prompts**: Customize how text gets rewritten
- **Multiple Selection Methods**: Automatic fallback methods for reliable text capture

## Requirements

- Windows 10/11
- Python 3.7 or higher
- OpenAI API key

## Installation

### Quick Start (Python)

1. **Clone this repository**:
   ```bash
   git clone https://github.com/AlexAPB1/instantgrammar.git
   cd instant-grammar
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your OpenAI API Key**:
   - Copy `config.ini.example` to `config.ini`
   - Edit `config.ini` and replace `YOUR_OPENAI_API_KEY_HERE` with your actual OpenAI API key
   - Get your API key from [OpenAI API Keys](https://platform.openai.com/api-keys)

4. **Run the application**:
   ```bash
   python instant_grammar.py
   ```

### Build Standalone Executable (Optional)

For advanced users who want to create a standalone executable:

1. **Install PyInstaller** (if not already installed):
   ```bash
   pip install pyinstaller
   ```

2. **Build executable**:
   ```bash
   python build_simple.py
   ```

3. **Find your executable** in the `dist/` folder

## First Time Setup

1. **Get your OpenAI API Key**:
   - Visit [OpenAI API Keys](https://platform.openai.com/api-keys)
   - Create a new API key (you'll need an OpenAI account)

2. **Configure the application**:
   - Copy `config.ini.example` to `config.ini` 
   - Edit `config.ini` and replace `YOUR_OPENAI_API_KEY_HERE` with your actual API key
   - Alternatively, you can enter the API key through the GUI when you first run the application

## Usage

⚠️ **IMPORTANT**: This application works best with **ONE PARAGRAPH at a time**. For optimal results, select individual sentences or single paragraphs rather than large blocks of text.

1. **Start the application** - A small GUI window will appear
2. **Select text** in any Windows application (Word, browser, notepad, etc.)
3. **Press Ctrl+Shift+R** (or your configured hotkey)
4. **Watch the magic** - The selected text will be automatically rewritten

## Advanced Configuration

You can customize the application by editing `config.ini`:

```ini
[API]
openai_api_key = your_api_key_here
model = gpt-4o

[HOTKEYS]
trigger_key = ctrl+shift+r

[PROMPTS]
default_prompt = Please re-write the following text to fix any typos or grammatical errors...

[SETTINGS]
auto_replace = true
show_notifications = true
debug_mode = false
play_sound = true
```

- **API Settings**: OpenAI API key and model selection (gpt-4o, gpt-3.5-turbo, etc.)
- **Hotkeys**: Change the trigger key combination 
- **Prompts**: Customize how text gets rewritten
- **Behavior**: Auto-replace vs clipboard copy, notifications, sound alerts, etc.

## How It Works

1. **Global Monitoring**: Uses Python libraries to monitor global hotkeys
2. **Text Capture**: Simulates Ctrl+C to capture selected text
3. **AI Processing**: Sends text to OpenAI API with rewriting instructions
4. **Text Replacement**: Automatically replaces original text with improved version

## Troubleshooting

### Common Issues

1. **"No module named 'X'"**: Install dependencies with `pip install -r requirements.txt`
2. **"API key not configured"**: Make sure you've copied `config.ini.example` to `config.ini` and added your OpenAI API key
3. **Hotkey not working**: Try running as administrator or check for hotkey conflicts with other applications
4. **Text not replacing**: Ensure the target application allows text replacement and that text is properly selected

### Logs

Check `instant_grammar.log` for detailed debugging information.

## Privacy & Security

- Text is sent to OpenAI's servers for processing
- No text is stored locally beyond temporary clipboard operations
- Review OpenAI's privacy policy for data handling details

## License

MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit issues, feature requests, or pull requests.

### Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/AlexAPB1/instantgrammar.git`
3. Install dependencies: `pip install -r requirements.txt`
4. Make your changes and test thoroughly
5. Submit a pull request

## Security

⚠️ **Never commit API keys or sensitive configuration data to the repository.** Use the provided `config.ini.example` template and add your actual `config.ini` to `.gitignore`.

## Changelog

### v1.0.1
- Initial open source release
- Added configuration template system
- Improved documentation
- Added comprehensive .gitignore