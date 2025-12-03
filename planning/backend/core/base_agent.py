"""
Abstract base class for planning agents

Defines the interface that both X(i,j,z) and G(n) agents must implement.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from core.models import AgentRecommendation, ModuleRecommendation


class BaseAgent(ABC):
    """
    Abstract base class for planning agents

    Both X(i,j,z) and G(n) agents inherit from this class and implement
    the recommend() method with their specific logic.
    """

    def __init__(self, agent_name: str, config: Dict[str, Any] = None):
        """
        Initialize the agent

        Args:
            agent_name: Name identifier for this agent
            config: Configuration dictionary for the agent
        """
        self.agent_name = agent_name
        self.config = config or {}

    @abstractmethod
    async def recommend(self, **kwargs) -> AgentRecommendation:
        """
        Generate module recommendations based on input

        This method must be implemented by subclasses.

        Args:
            **kwargs: Input parameters specific to each agent type

        Returns:
            AgentRecommendation with list of recommended modules and scores
        """
        pass

    def get_name(self) -> str:
        """Get the agent's name"""
        return self.agent_name

    def get_config(self) -> Dict[str, Any]:
        """Get the agent's configuration"""
        return self.config

    def normalize_scores(self, recommendations: List[ModuleRecommendation]) -> List[ModuleRecommendation]:
        """
        Normalize recommendation scores to ensure they sum to 1.0

        Args:
            recommendations: List of module recommendations with scores

        Returns:
            List with normalized scores
        """
        if not recommendations:
            return recommendations

        total_score = sum(rec.score for rec in recommendations)

        if total_score == 0:
            # If all scores are 0, give equal weight
            equal_score = 1.0 / len(recommendations)
            for rec in recommendations:
                rec.score = equal_score
        else:
            # Normalize to sum to 1.0
            for rec in recommendations:
                rec.score = rec.score / total_score

        return recommendations

    def filter_top_k(self, recommendations: List[ModuleRecommendation], k: int) -> List[ModuleRecommendation]:
        """
        Filter to top K recommendations by score

        Args:
            recommendations: List of module recommendations
            k: Number of top recommendations to return

        Returns:
            Top K recommendations sorted by score (descending)
        """
        sorted_recs = sorted(recommendations, key=lambda x: x.score, reverse=True)
        return sorted_recs[:k]
