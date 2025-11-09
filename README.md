# IT Helpdesk Bot 🤖

An intelligent IT helpdesk assistant powered by Mistral 7B, featuring autonomous troubleshooting capabilities and multiple interface options.

## Features

### Core Capabilities
- **Intelligent Helpdesk**: AI-powered IT support using fine-tuned Mistral 7B model
- **Autonomous Agent**: Proactive IT monitoring and automated problem resolution
- **Network Monitoring**: Real-time ping monitoring with alert systems
- **Multi-Interface Support**: Command-line, web interface, and autonomous modes
- **Comprehensive Logging**: Detailed action tracking and troubleshooting history

### Supported Issues
- Password resets and login problems
- Hardware troubleshooting (printers, mice, USB devices)
- Software issues (blue screens, viruses, slow performance)
- Network connectivity problems
- File recovery assistance
- System performance optimization

## Project Structure

```
├── autonomous_it_agent.py     # Main autonomous agent with proactive capabilities
├── helpdesk.py               # Core helpdesk bot implementation
├── verbose_helpdesk_agent.py # Enhanced helpdesk with detailed responses
├── web_it_agent.py          # Web-based interface for the agent
├── ping_monitor.py          # Network monitoring and alerting system
├── ping_monitor.ps1         # PowerShell ping monitoring script
├── ping_alert_oneliner.ps1  # One-liner alert script
├── finetune.py             # Model fine-tuning utilities
├── prepare_data.py         # Data preparation for training
├── Modelfile               # Ollama model configuration
├── intents.json            # Training intents and responses
├── helpdesk_train.jsonl    # Fine-tuning training data
└── requirements.txt        # Python dependencies (create if needed)
```

## Quick Start

### Prerequisites
- Python 3.8+
- Ollama installed and running
- Mistral 7B model (will be downloaded automatically)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/rftheisen/autonomous-it-agent.git
   cd autonomous-it-agent
   ```

2. **Install Python dependencies**
   ```bash
   pip install requests psutil
   ```

3. **Set up the model**
   ```bash
   # Create the custom IT helpdesk model
   ollama create it-helpdesk-mistral -f Modelfile

   # Or pull the base model if you prefer
   ollama pull mistral:7b
   ```

### Usage

#### Basic Helpdesk Chat
```python
from helpdesk import OllamaHelpdeskBot

bot = OllamaHelpdeskBot()
response = bot.send_message("My computer is running slow")
print(response)
```

#### Autonomous Agent Mode
```python
from autonomous_it_agent import AutonomousITAgent

agent = AutonomousITAgent()
agent.start_monitoring()  # Starts proactive monitoring
```

#### Web Interface
```python
from web_it_agent import WebITAgent

agent = WebITAgent()
agent.run()  # Starts web server on localhost:5000
```

#### Network Monitoring
```bash
python ping_monitor.py
# Or run the PowerShell version
./ping_monitor.ps1
```

## Model Training

### Fine-tune the Model
```bash
# Prepare training data
python prepare_data.py

# Fine-tune the model
python finetune.py
```

### Training Data
- `helpdesk_train.jsonl`: Fine-tuning examples
- `intents.json`: Intent classification data
- `Modelfile`: Model configuration and system prompts

## Configuration

### Automation Levels
The autonomous agent supports different automation levels:
- `conservative`: Manual approval required for actions
- `moderate`: Automated for safe operations
- `aggressive`: Full automation (use with caution)

### System Requirements
- **RAM**: Minimum 8GB, recommended 16GB+
- **Storage**: ~4GB for base model, more for fine-tuned versions
- **OS**: Windows, macOS, or Linux

## API Endpoints (Web Interface)

- `GET /`: Main chat interface
- `POST /chat`: Send message and get response
- `GET /system`: System information and status
- `GET /logs`: View agent activity logs

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source. Please check the license file for details.

## Safety & Security

- The bot prioritizes user safety and data protection
- Complex issues are escalated to human specialists
- All actions are logged for audit purposes
- No sensitive data is transmitted without user consent

## Troubleshooting

### Common Issues
1. **Model not found**: Run `ollama pull mistral:7b`
2. **Connection refused**: Ensure Ollama is running on port 11434
3. **Memory issues**: Reduce model context or use smaller model
4. **Slow responses**: Adjust temperature and context parameters

### Logs
Check `it_agent_log.txt` for detailed operation logs and error messages.

## Future Enhancements

- [ ] Multi-language support
- [ ] Integration with ticketing systems (Jira, ServiceNow)
- [ ] Voice interface capabilities
- [ ] Advanced automation for routine tasks
- [ ] Mobile app companion

---

Built with ❤️ using Ollama and Mistral 7B
