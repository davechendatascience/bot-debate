# Bot Debate

A CLI system for LLM debates using Perplexity's sonar-reasoning model.

## Features

- 🤖 **AI vs AI Debates**: Two LLMs debate on any topic
- 🧠 **Sonar-Reasoning**: Uses Perplexity's advanced reasoning model
- ⚖️ **Impartial Scoring**: Third-party scoring agent evaluates each round
- 📊 **Real-time Progress**: Beautiful CLI with progress tracking
- 🔄 **Context Management**: Smart context window optimization
- 🎯 **Configurable**: Customizable debate parameters

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd bot-debate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your environment:
```bash
cp env.example .env
# Edit .env and add your Perplexity API key
```

## Quick Start

1. **Get a Perplexity API key** from [Perplexity AI](https://perplexity.ai)

2. **Set up your environment**:
```bash
# Copy the example file
cp env.example .env

# Edit .env and add your API key
echo "PERPLEXITY_API_KEY=your_api_key_here" > .env
```

3. **Run a debate**:
```bash
python debate_cli.py "The future of artificial intelligence" --max-rounds 5
```

## Sample Debate Topics

Here are some engaging topics to get you started:

### Technology & AI
- "Should artificial intelligence be regulated by governments?"
- "Is remote work better than office work for tech companies?"
- "Should social media platforms be held responsible for content moderation?"
- "Is cryptocurrency a viable replacement for traditional banking?"
- "Should autonomous vehicles be allowed on public roads?"

### Society & Ethics
- "Is universal basic income a good solution for economic inequality?"
- "Should genetic engineering be used to enhance human capabilities?"
- "Is the death penalty an effective deterrent for crime?"
- "Should voting be mandatory in democratic elections?"
- "Is censorship ever justified in a free society?"

### Environment & Climate
- "Should nuclear energy be part of the solution to climate change?"
- "Is geoengineering a viable approach to combat global warming?"
- "Should meat consumption be reduced to fight climate change?"
- "Is carbon pricing the most effective climate policy?"
- "Should developing countries be held to the same environmental standards as developed ones?"

### Education & Work
- "Should college education be free for all students?"
- "Is the traditional 9-to-5 work model outdated?"
- "Should standardized testing be abolished in schools?"
- "Is remote learning as effective as in-person education?"
- "Should companies be required to provide unlimited vacation time?"

### Health & Medicine
- "Should healthcare be a universal right?"
- "Is alternative medicine as valid as conventional medicine?"
- "Should vaccination be mandatory for all citizens?"
- "Is gene therapy ethical for non-life-threatening conditions?"
- "Should mental health days be mandatory in the workplace?"

### Politics & Governance
- "Should there be term limits for all elected officials?"
- "Is direct democracy better than representative democracy?"
- "Should lobbying be banned in politics?"
- "Is a one-world government a good idea?"
- "Should voting age be lowered to 16?"

### Philosophy & Ethics
- "Is it ever morally acceptable to lie?"
- "Should animals have the same rights as humans?"
- "Is it better to be loved or feared as a leader?"
- "Should we prioritize individual freedom or collective security?"
- "Is there such a thing as objective morality?"

## Usage

### Basic Usage

```bash
# Simple debate with default settings
python -m bot_debate.cli.interface

# Custom topic
python -m bot_debate.cli.interface --topic "Climate change solutions"

# Custom parameters
python -m bot_debate.cli.interface \
  --topic "Remote work vs office work" \
  --max-rounds 15 \
  --score-threshold 0.8
```

### Advanced Configuration

```bash
# Custom debater names and positions
python -m bot_debate.cli.interface \
  --topic "The benefits of renewable energy" \
  --debater-a-name "Renewable Advocate" \
  --debater-a-position "Renewable energy is the future" \
  --debater-b-name "Fossil Fuel Defender" \
  --debater-b-position "Fossil fuels are still necessary"
```

### Command Line Options

- `--topic, -t`: Debate topic (default: "The impact of AI on employment")
- `--max-rounds, -r`: Maximum number of rounds (default: 20)
- `--score-threshold, -s`: Score threshold for termination (default: 0.7)
- `--debater-a-name`: Name for debater A (default: "Proponent")
- `--debater-b-name`: Name for debater B (default: "Opponent")
- `--debater-a-position`: Position for debater A
- `--debater-b-position`: Position for debater B
- `--config, -c`: Configuration file path
- `--output, -o`: Output directory for results
- `--verbose, -v`: Enable verbose logging
- `--quiet, -q`: Suppress output except errors

## How It Works

### Debate Flow

1. **Initialization**: Two debaters are created with their positions
2. **Round Execution**: 
   - Each debater generates an argument based on context
   - A scoring agent evaluates both arguments
   - Scores are recorded (must sum to 1.0)
3. **Termination**: Debate ends when:
   - One side reaches the score threshold (default: 0.7)
   - Maximum rounds reached (default: 20)
   - Manual termination

### Context Management

- **Debaters see**: Opponent's arguments and their own history
- **Debaters DON'T see**: Scoring information or cumulative scores
- **Scoring agent sees**: All arguments and previous scores for context
- **Smart compression**: Older rounds are summarized to fit token limits

### Scoring System

- Each round is scored by an impartial LLM judge
- Scores range from 0.0 to 1.0 and must sum to 1.0
- Cumulative scores determine the winner
- Scoring reasoning is provided for transparency

## Configuration

### Environment Variables

Create a `.env` file with:

```bash
# Required
PERPLEXITY_API_KEY=your_api_key_here

# Optional
DEBATE_MAX_ROUNDS=20
DEBATE_SCORE_THRESHOLD=0.7
DEBATE_TOPIC="The impact of AI on employment"
LOG_LEVEL=INFO
```

### Configuration File

You can also use a YAML configuration file:

```yaml
debate:
  max_rounds: 20
  score_threshold: 0.7
  topic: "The impact of AI on employment"

providers:
  perplexity:
    model: "sonar-reasoning"
    api_key: "${PERPLEXITY_API_KEY}"
    max_tokens: 1000
    temperature: 0.7
```

## Architecture

The system uses a modular, pluggable architecture:

- **DebateEngine**: Orchestrates the debate process
- **Debaters**: Generate arguments using LLM providers
- **Scorers**: Evaluate arguments impartially
- **Providers**: Handle LLM API interactions
- **Context Management**: Optimizes token usage
- **Observers**: Track debate progress and events

## Development

### Project Structure

```
bot-debate/
├── src/bot_debate/
│   ├── core/           # Core debate logic
│   ├── debaters/       # Debate participant implementations
│   ├── scorers/        # Scoring agent implementations
│   ├── providers/      # LLM provider abstractions
│   ├── cli/           # Command-line interface
│   └── utils/         # Utility functions
├── config/            # Configuration files
├── tests/             # Test files
└── docs/              # Documentation
```

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black src/
flake8 src/
mypy src/
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation
- Review the examples in the `docs/` directory
