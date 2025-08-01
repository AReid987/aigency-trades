"""MoneyMAgents: Multi-Agent LLM Financial Trading Framework"""

__version__ = "0.1.0"
__author__ = "Antonio Reid"
__email__ = "read.musik@gmail.com"

# Package metadata
__description__ = "Multi-Agents LLM Financial Trading Framework"
__url__ = "https://github.com/TauricResearch/TradingAgents"

# Import main components for easier access
try:
    from .default_config import DEFAULT_CONFIG
    from .graph.trading_graph import TradingAgentsGraph
except ImportError:
    # Handle import errors gracefully during development
    pass

__all__ = [
    "DEFAULT_CONFIG",
    "TradingAgentsGraph",
]