# LLM Debate CLI System Design

## Overview

A modular CLI system that facilitates debates between two LLMs using Perplexity's sonar-reasoning model, with a third-party scoring agent to determine debate outcomes. The system implements a pluggable architecture that allows for easy extension and modification of debate components.

## System Architecture

### Core Components

#### 1. Debate Engine (`DebateEngine`)
- **Purpose**: Orchestrates the entire debate process
- **Responsibilities**:
  - Manages debate state and flow
  - Coordinates between debaters and scorer
  - Implements termination conditions
  - Handles round progression

#### 2. LLM Debaters (`LLMDebater`)
- **Purpose**: Represents individual debate participants
- **Responsibilities**:
  - Generate arguments using Perplexity's sonar-reasoning
  - Maintain debate position and context
  - Format responses appropriately

#### 3. Scoring Agent (`ScoringAgent`)
- **Purpose**: Evaluates debate performance and assigns scores
- **Responsibilities**:
  - Analyze debate rounds
  - Assign scores (0-1 scale, must sum to 1)
  - Provide reasoning for scores
  - Determine debate outcome

#### 4. Debate State Manager (`DebateState`)
- **Purpose**: Tracks debate progress and history
- **Responsibilities**:
  - Store debate history
  - Track scores over time
  - Maintain round count
  - Store termination conditions

#### 5. CLI Interface (`CLIInterface`)
- **Purpose**: User interaction layer
- **Responsibilities**:
  - Parse command line arguments
  - Display debate progress
  - Handle user input
  - Format output

## Design Patterns

### 1. Strategy Pattern
- **Implementation**: Different LLM providers can be plugged in
- **Benefits**: Easy to switch between different reasoning models
- **Example**: `SonarReasoningStrategy`, `StandardLLMStrategy`

### 2. Observer Pattern
- **Implementation**: Debate events notify observers
- **Benefits**: Decoupled components, easy to add logging/monitoring
- **Example**: `DebateObserver` for logging, `ScoreTracker` for analytics

### 3. Factory Pattern
- **Implementation**: Create debaters and scorers based on configuration
- **Benefits**: Flexible component creation
- **Example**: `DebaterFactory`, `ScorerFactory`

### 4. Command Pattern
- **Implementation**: Debate actions as commands
- **Benefits**: Undo/redo capabilities, command queuing
- **Example**: `DebateCommand`, `ScoreCommand`

## Context Management System

### Context Window Strategy

The system implements a sophisticated context management system to handle the dual requirements of:
1. **Cross-debater context**: Each side receives the other's arguments
2. **Self-context**: Each debater maintains its own argument history
3. **Token efficiency**: Optimize context window usage
4. **Score isolation**: Debaters cannot see scoring information (only the scoring agent can)

### Context Architecture

```python
class DebateContext:
    def __init__(self, max_context_tokens: int = 8000):
        self.max_context_tokens = max_context_tokens
        self.round_history = []
        self.debater_a_history = []
        self.debater_b_history = []
        self.topic_context = ""
        self.scoring_history = []
    
    def add_round(self, round_data: RoundData):
        """Add a complete round to context"""
        self.round_history.append(round_data)
        self._update_debater_histories(round_data)
        self._trim_context_if_needed()
    
    def get_debater_context(self, debater_id: str) -> str:
        """Get context for a specific debater"""
        if debater_id == "debater_a":
            return self._build_context_for_debater_a()
        else:
            return self._build_context_for_debater_b()
    
    def _trim_context_if_needed(self):
        """Intelligently trim context to fit within token limits"""
        if self._estimate_tokens() > self.max_context_tokens:
            self._apply_context_compression()
```

### Context Compression Strategies

#### 1. **Sliding Window with Summarization**
```python
class ContextCompressor:
    def __init__(self, window_size: int = 5):
        self.window_size = window_size
    
    def compress_old_rounds(self, rounds: List[RoundData]) -> str:
        """Summarize older rounds while keeping recent ones detailed"""
        if len(rounds) <= self.window_size:
            return self._format_full_rounds(rounds)
        
        recent_rounds = rounds[-self.window_size:]
        older_rounds = rounds[:-self.window_size]
        
        summary = self._summarize_rounds(older_rounds)
        recent_details = self._format_full_rounds(recent_rounds)
        
        return f"{summary}\n\n{recent_details}"
```

#### 2. **Argument Summarization**
```python
class ArgumentSummarizer:
    async def summarize_arguments(self, arguments: List[str]) -> str:
        """Use LLM to create concise summaries of previous arguments"""
        prompt = f"""
        Summarize these debate arguments into key points:
        {chr(10).join(arguments)}
        
        Focus on:
        - Main claims made
        - Evidence presented
        - Counter-arguments
        - Logical structure
        """
        return await self.llm_provider.generate(prompt)
```

#### 3. **Hierarchical Context Management**
```python
class HierarchicalContext:
    def __init__(self):
        self.topic_level = ""      # Topic and initial positions
        self.debate_level = ""     # Overall debate progress
        self.round_level = ""      # Current and recent rounds
        self.argument_level = ""   # Specific argument details
    
    def build_context(self, debater_id: str) -> str:
        """Build context with different levels of detail"""
        return f"""
        TOPIC: {self.topic_level}
        
        DEBATE PROGRESS: {self.debate_level}
        
        RECENT ROUNDS: {self.round_level}
        
        CURRENT ARGUMENTS: {self.argument_level}
        """
```

## API Integration

### Enhanced Perplexity Sonar-Reasoning Integration

```python
class PerplexitySonarReasoning:
    def __init__(self, api_key: str, model: str = "sonar-reasoning"):
        self.api_key = api_key
        self.model = model
        self.context_manager = ContextManager()
    
    async def generate_argument(self, 
                               topic: str, 
                               position: str, 
                               debate_context: DebateContext,
                               round_number: int) -> str:
        """
        Generate a debate argument using sonar-reasoning with full context
        """
        # Get optimized context for this debater
        context = debate_context.get_debater_context(self.debater_id)
        
        prompt = self._build_reasoning_prompt(
            topic=topic,
            position=position,
            context=context,
            round_number=round_number
        )
        
        response = await self._call_perplexity_api(prompt)
        return self._extract_argument(response)
    
    def _build_reasoning_prompt(self, topic: str, position: str, 
                              context: str, round_number: int) -> str:
        return f"""
        You are participating in a structured debate on: {topic}
        
        Your position: {position}
        Current round: {round_number}
        
        DEBATE CONTEXT:
        {context}
        
        Instructions:
        1. Acknowledge and respond to your opponent's previous arguments
        2. Build upon your own previous arguments
        3. Present new evidence or reasoning
        4. Maintain logical consistency with your position
        5. Use sonar-reasoning to develop sophisticated arguments
        
        Generate your argument:
        """
```

### Scoring Agent Integration

```python
class ScoringAgent:
    def __init__(self, llm_provider: LLMProvider):
        self.llm_provider = llm_provider
    
    async def score_round(self, 
                          debater_a_argument: str, 
                          debater_b_argument: str,
                          topic: str) -> Tuple[float, float, str]:
        """
        Score a debate round and return scores for both debaters
        Returns: (score_a, score_b, reasoning)
        """
        prompt = self._build_scoring_prompt(debater_a_argument, debater_b_argument, topic)
        response = await self.llm_provider.generate(prompt)
        return self._parse_scores(response)
```

## Debate Flow

### 1. Initialization Phase
```
1. Parse CLI arguments (topic, debater configs, threshold, max_rounds)
2. Initialize debate components
3. Set up debate state
4. Configure LLM providers
```

### 2. Debate Loop with Context Management
```
For each round:
1. Update context with previous round data
2. Generate arguments with full context:
   - Each debater receives opponent's previous arguments
   - Each debater maintains its own argument history
   - Context is optimized for token limits
3. Debaters generate arguments (parallel execution)
4. Scoring agent evaluates arguments with context
5. Update debate state with scores and context
6. Check termination conditions:
   - Score threshold reached?
   - Max rounds exceeded?
7. If not terminated, continue to next round
```

### 3. Context Flow Architecture

```python
class DebateRound:
    def __init__(self, round_number: int, topic: str, context: DebateContext):
        self.round_number = round_number
        self.topic = topic
        self.context = context
        self.debater_a_argument = None
        self.debater_b_argument = None
        self.scores = None
    
    async def execute_round(self, debater_a: LLMDebater, debater_b: LLMDebater, scorer: ScoringAgent):
        """Execute a complete debate round with context management"""
        
        # 1. Prepare context for each debater
        context_a = self.context.get_debater_context("debater_a")
        context_b = self.context.get_debater_context("debater_b")
        
        # 2. Generate arguments in parallel with full context
        tasks = [
            debater_a.generate_argument(self.topic, context_a, self.round_number),
            debater_b.generate_argument(self.topic, context_b, self.round_number)
        ]
        
        arguments = await asyncio.gather(*tasks)
        self.debater_a_argument, self.debater_b_argument = arguments
        
        # 3. Score the round with context
        scoring_context = self.context.get_scoring_context()
        self.scores = await scorer.score_round(
            self.debater_a_argument,
            self.debater_b_argument,
            self.topic,
            scoring_context
        )
        
        # 4. Update context with new round data
        round_data = RoundData(
            round_number=self.round_number,
            debater_a_argument=self.debater_a_argument,
            debater_b_argument=self.debater_b_argument,
            scores=self.scores
        )
        self.context.add_round(round_data)
        
        return round_data
```

### 3. Termination Conditions
- **Score Threshold**: When one side's cumulative score exceeds threshold (default: 0.7)
- **Hard Limit**: Maximum 20 rounds
- **User Interruption**: Manual termination via CLI

## Configuration System

### Debate Configuration
```yaml
debate:
  topic: "The impact of AI on employment"
  max_rounds: 20
  score_threshold: 0.7
  debaters:
    - name: "Proponent"
      position: "AI will create more jobs than it destroys"
      llm_config:
        provider: "perplexity"
        model: "sonar-reasoning"
        api_key: "${PERPLEXITY_API_KEY}"
    - name: "Opponent"
      position: "AI will cause widespread unemployment"
      llm_config:
        provider: "perplexity"
        model: "sonar-reasoning"
        api_key: "${PERPLEXITY_API_KEY}"
  scorer:
    provider: "perplexity"
    model: "sonar-reasoning"
    api_key: "${PERPLEXITY_API_KEY}"
```

## File Structure

```
bot-debate/
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── debate_engine.py
│   │   ├── debate_state.py
│   │   └── debate_observer.py
│   ├── debaters/
│   │   ├── __init__.py
│   │   ├── base_debater.py
│   │   ├── llm_debater.py
│   │   └── perplexity_debater.py
│   ├── scorers/
│   │   ├── __init__.py
│   │   ├── base_scorer.py
│   │   ├── llm_scorer.py
│   │   └── perplexity_scorer.py
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base_provider.py
│   │   ├── perplexity_provider.py
│   │   └── provider_factory.py
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── interface.py
│   │   └── argument_parser.py
│   └── utils/
│       ├── __init__.py
│       ├── config_loader.py
│       ├── logger.py
│       └── formatters.py
├── config/
│   ├── default.yaml
│   └── examples/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── fixtures/
├── docs/
│   ├── api/
│   └── examples/
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── README.md
```

## Key Features

### 1. Modular Architecture
- **Pluggable Components**: Easy to swap LLM providers, scoring methods
- **Interface-Based Design**: Clear contracts between components
- **Dependency Injection**: Loose coupling between modules

### 2. Async/Await Support
- **Concurrent Execution**: Debaters can generate arguments in parallel
- **Non-blocking I/O**: Efficient API calls
- **Scalable**: Can handle multiple debates simultaneously

### 3. Comprehensive Logging
- **Structured Logging**: JSON-formatted logs for analysis
- **Debug Information**: Detailed argument generation logs
- **Performance Metrics**: Timing and token usage tracking

### 4. Configuration Management
- **YAML Configuration**: Human-readable config files
- **Environment Variables**: Secure API key management
- **Validation**: Config validation with clear error messages

## Usage Examples

### Basic Usage
```bash
python -m bot_debate.cli --topic "Climate change solutions" --rounds 10
```

### Advanced Configuration
```bash
python -m bot_debate.cli --config config/custom_debate.yaml --output results/
```

### API Key Management
```bash
export PERPLEXITY_API_KEY="your-api-key"
python -m bot_debate.cli --topic "AI ethics"
```

## Error Handling

### 1. API Failures
- **Retry Logic**: Exponential backoff for API calls
- **Fallback Strategies**: Alternative models if primary fails
- **Graceful Degradation**: Continue debate with reduced functionality

### 2. Invalid Configurations
- **Validation**: Comprehensive config validation
- **Clear Error Messages**: Helpful error descriptions
- **Default Values**: Sensible defaults for missing config

### 3. Network Issues
- **Timeout Handling**: Configurable timeouts
- **Connection Pooling**: Efficient connection management
- **Offline Mode**: Local caching for development

## Context Window Optimization

### Token Management Strategy

The system implements a multi-layered approach to context window management:

#### 1. **Dynamic Context Allocation**
```python
class ContextAllocator:
    def __init__(self, max_tokens: int = 8000):
        self.max_tokens = max_tokens
        self.topic_tokens = 200      # Fixed for topic/position
        self.scoring_tokens = 300   # Fixed for scoring context
        self.available_tokens = max_tokens - 500  # Reserve for topic/scoring
    
    def allocate_context(self, round_count: int) -> ContextAllocation:
        """Dynamically allocate tokens based on debate progress"""
        if round_count <= 3:
            # Early rounds: full context
            return ContextAllocation(
                recent_rounds=round_count,
                summary_rounds=0,
                token_budget=self.available_tokens
            )
        elif round_count <= 10:
            # Mid debate: sliding window
            return ContextAllocation(
                recent_rounds=5,
                summary_rounds=round_count - 5,
                token_budget=self.available_tokens
            )
        else:
            # Late debate: heavy summarization
            return ContextAllocation(
                recent_rounds=3,
                summary_rounds=round_count - 3,
                token_budget=self.available_tokens
            )
```

#### 2. **Intelligent Context Compression**
```python
class ContextCompressor:
    def __init__(self):
        self.compression_levels = {
            'light': 0.8,    # 20% reduction
            'medium': 0.6,   # 40% reduction  
            'heavy': 0.4     # 60% reduction
        }
    
    def compress_context(self, context: str, target_tokens: int) -> str:
        """Compress context to fit within token budget"""
        current_tokens = self._estimate_tokens(context)
        
        if current_tokens <= target_tokens:
            return context
        
        # Apply compression strategies
        if current_tokens / target_tokens > 2:
            return self._heavy_compression(context, target_tokens)
        elif current_tokens / target_tokens > 1.5:
            return self._medium_compression(context, target_tokens)
        else:
            return self._light_compression(context, target_tokens)
    
    def _heavy_compression(self, context: str, target_tokens: int) -> str:
        """Heavy compression: extract only key points"""
        # Use LLM to extract key arguments and counter-arguments
        return self._extract_key_points(context)
    
    def _medium_compression(self, context: str, target_tokens: int) -> str:
        """Medium compression: summarize older rounds"""
        return self._summarize_older_content(context)
    
    def _light_compression(self, context: str, target_tokens: int) -> str:
        """Light compression: remove redundant phrases"""
        return self._remove_redundancy(context)
```

#### 3. **Context Prioritization**
```python
class ContextPrioritizer:
    def prioritize_context(self, context: DebateContext, debater_id: str) -> str:
        """Prioritize context based on relevance to current debater"""
        priority_order = [
            "opponent_recent_arguments",    # Most important
            "own_argument_history",         # Important for consistency
            "scoring_feedback",             # Important for strategy
            "topic_context",               # Always needed
            "older_rounds"                 # Least important
        ]
        
        prioritized_context = ""
        remaining_tokens = self.max_tokens
        
        for priority in priority_order:
            section = self._get_context_section(context, priority, debater_id)
            section_tokens = self._estimate_tokens(section)
            
            if section_tokens <= remaining_tokens:
                prioritized_context += section
                remaining_tokens -= section_tokens
            else:
                # Compress this section to fit
                compressed = self._compress_to_fit(section, remaining_tokens)
                prioritized_context += compressed
                break
        
        return prioritized_context
```

### Context Window Strategies

#### Strategy 1: **Optimized Word Limits**
- **250-word argument limit**: Each debater argument limited to 250 words
- **Extended context**: Can fit 10+ rounds in context window
- **No compression needed**: Full argument history maintained
- **Token efficiency**: ~2500 words for 10 rounds vs previous ~5000 words

#### Strategy 2: **Sliding Window with Smart Summarization**
- Keep last N rounds in full detail
- Summarize older rounds using LLM
- Maintain argument thread continuity

#### Strategy 3: **Hierarchical Context**
- **Level 1**: Topic and positions (always present)
- **Level 2**: Current round arguments (full detail)
- **Level 3**: Recent rounds (compressed)
- **Level 4**: Historical summary (highly compressed)

#### Strategy 4: **Argument Threading**
- Track argument threads across rounds
- Maintain logical connections
- Compress resolved threads, keep active ones

### Context Quality Metrics

```python
class ContextQualityMetrics:
    def __init__(self):
        self.metrics = {
            'coherence_score': 0.0,      # How well arguments connect
            'completeness_score': 0.0,   # How much context is preserved
            'relevance_score': 0.0,     # How relevant to current round
            'efficiency_score': 0.0     # Token usage efficiency
        }
    
    def evaluate_context_quality(self, original_context: str, 
                                compressed_context: str) -> Dict[str, float]:
        """Evaluate how well context compression preserves important information"""
        return {
            'coherence_score': self._measure_coherence(compressed_context),
            'completeness_score': self._measure_completeness(original_context, compressed_context),
            'relevance_score': self._measure_relevance(compressed_context),
            'efficiency_score': self._measure_efficiency(original_context, compressed_context)
        }
```

## Performance Considerations

### 1. Context Caching
- **Context Caching**: Cache compressed contexts for reuse
- **Argument Caching**: Cache similar argument patterns
- **Model Caching**: Reuse model instances for summarization

### 2. Token Optimization
- **Smart Truncation**: Remove less important content first
- **Compression Algorithms**: Use LLM-based summarization
- **Context Reuse**: Reuse context across similar rounds

### 3. Memory Management
- **Streaming Context**: Process context in chunks
- **Lazy Loading**: Load context sections on demand
- **Memory Monitoring**: Track context memory usage

## Testing Strategy

### 1. Unit Tests
- **Component Testing**: Test individual components
- **Mocking**: Mock external API calls
- **Edge Cases**: Test boundary conditions

### 2. Integration Tests
- **End-to-End**: Full debate flow testing
- **API Integration**: Test with real APIs (sandbox)
- **Performance**: Load testing

### 3. Test Data
- **Fixtures**: Reusable test data
- **Scenarios**: Common debate scenarios
- **Edge Cases**: Unusual but valid inputs

## Future Extensions

### 1. Additional LLM Providers
- **OpenAI Integration**: GPT models
- **Anthropic Integration**: Claude models
- **Local Models**: Ollama integration

### 2. Advanced Scoring
- **Multi-criteria Scoring**: Different evaluation dimensions
- **Human-in-the-loop**: Human scoring integration
- **Historical Analysis**: Learn from past debates

### 3. Visualization
- **Real-time Dashboard**: Live debate monitoring
- **Score Charts**: Visual score progression
- **Argument Analysis**: Argument quality metrics

### 4. Debate Formats
- **Multiple Rounds**: Different debate structures
- **Team Debates**: Multiple debaters per side
- **Audience Participation**: Crowd-sourced scoring

## Security Considerations

### 1. API Key Management
- **Environment Variables**: Secure key storage
- **Key Rotation**: Support for key updates
- **Audit Logging**: Track API usage

### 2. Input Validation
- **Sanitization**: Clean user inputs
- **Rate Limiting**: Prevent abuse
- **Content Filtering**: Appropriate content only

### 3. Data Privacy
- **Local Storage**: Minimize external data storage
- **Encryption**: Encrypt sensitive data
- **Retention Policies**: Data cleanup policies

This design provides a robust, modular foundation for the LLM debate CLI system while maintaining flexibility for future enhancements and extensions.
