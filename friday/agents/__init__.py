"""
FRIDAY 2.0 - Specialized Agents Module
"""

from .orchestrator import AgentOrchestrator
from .news_agent import NewsAgent
from .market_agent import MarketAgent
from .ai_tech_agent import AITechAgent
from .weather_agent import WeatherAgent
from .research_agent import ResearchAgent

__all__ = [
    "AgentOrchestrator",
    "NewsAgent",
    "MarketAgent",
    "AITechAgent",
    "WeatherAgent",
    "ResearchAgent"
]
