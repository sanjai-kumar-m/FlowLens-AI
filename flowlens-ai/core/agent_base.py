"""
FlowLens AI - Agent Base Class
All agents inherit from this base class
"""

from abc import ABC, abstractmethod
from typing import Any, Dict
import logging
import traceback

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract base class for all FlowLens AI agents.
    Each agent must have a single responsibility and produce deterministic output.
    """
    
    def __init__(self, agent_name: str):
        self.agent_name = agent_name
        self.logger = logging.getLogger(f"agents.{agent_name}")
    
    @abstractmethod
    def execute(self, input_data: Any) -> Any:
        """
        Execute the agent's logic with given input.
        Must return structured, deterministic output.
        """
        pass
    
    def run(self, input_data: Any) -> Dict[str, Any]:
        """
        Run agent with error handling and logging.
        Returns standardized result dict.
        """
        try:
            self.logger.info(f"Starting {self.agent_name} execution")
            result = self.execute(input_data)
            self.logger.info(f"{self.agent_name} completed successfully")
            
            return {
                "success": True,
                "agent": self.agent_name,
                "result": result,
                "error": None
            }
            
        except Exception as e:
            self.logger.error(f"{self.agent_name} failed: {str(e)}")
            self.logger.error(traceback.format_exc())
            
            return {
                "success": False,
                "agent": self.agent_name,
                "result": None,
                "error": {
                    "type": type(e).__name__,
                    "message": str(e),
                    "traceback": traceback.format_exc()
                }
            }
    
    def validate_input(self, input_data: Any) -> bool:
        """
        Validate input data before processing.
        Override in subclasses for specific validation.
        """
        return input_data is not None
