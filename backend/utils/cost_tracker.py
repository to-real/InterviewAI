"""
InterviewAI Cost Tracking System
Tracks API usage and costs for Claude and other services.
"""

import time
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json

from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger("cost_tracker")


@dataclass
class APICall:
    """Represents a single API call with cost information."""
    timestamp: float
    agent: str
    action: str
    input_tokens: int
    output_tokens: int
    cost: float
    model: str


class CostTracker:
    """
    Tracks and analyzes API usage costs.

    Pricing (approximate for Claude Sonnet 4):
    - Input: $3 per 1M tokens
    - Output: $15 per 1M tokens
    """

    def __init__(self):
        self.calls: List[APICall] = []
        self.daily_limit = settings.daily_cost_limit
        self.model_pricing = {
            "claude-sonnet-4": {
                "input_per_million": 3.0,
                "output_per_million": 15.0
            }
        }

    def record_call(
        self,
        agent: str,
        action: str,
        input_tokens: int,
        output_tokens: int,
        model: str = "claude-sonnet-4"
    ) -> APICall:
        """
        Record an API call with its cost.

        Args:
            agent: Agent name that made the call
            action: Action being performed
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            model: Model used for the call

        Returns:
            APICall object with cost information
        """
        # Calculate cost
        pricing = self.model_pricing.get(model, self.model_pricing["claude-sonnet-4"])
        input_cost = (input_tokens * pricing["input_per_million"]) / 1_000_000
        output_cost = (output_tokens * pricing["output_per_million"]) / 1_000_000
        total_cost = input_cost + output_cost

        # Create call record
        call = APICall(
            timestamp=time.time(),
            agent=agent,
            action=action,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=total_cost,
            model=model
        )

        self.calls.append(call)

        # Log the call
        logger.info(
            f"API call recorded: {agent}.{action} - "
            f"{input_tokens} input, {output_tokens} output - ${total_cost:.4f}"
        )

        # Check daily limit
        daily_cost = self.get_daily_cost()
        if daily_cost > self.daily_limit:
            logger.warning(
                f"Daily cost limit exceeded: ${daily_cost:.2f} > ${self.daily_limit:.2f}"
            )

        return call

    def get_daily_cost(self, date: Optional[datetime] = None) -> float:
        """
        Get total cost for a specific day.

        Args:
            date: Date to calculate cost for (defaults to today)

        Returns:
            Total cost for the day
        """
        if date is None:
            date = datetime.now()

        # Start of the day
        day_start = datetime(date.year, date.month, date.day).timestamp()
        day_end = day_start + 24 * 3600

        daily_calls = [
            call for call in self.calls
            if day_start <= call.timestamp < day_end
        ]

        return sum(call.cost for call in daily_calls)

    def get_total_cost(self) -> float:
        """Get total cost since tracking started."""
        return sum(call.cost for call in self.calls)

    def get_cost_by_agent(self, agent: str) -> float:
        """Get total cost for a specific agent."""
        agent_calls = [call for call in self.calls if call.agent == agent]
        return sum(call.cost for call in agent_calls)

    def get_summary(self) -> Dict:
        """Get comprehensive cost summary."""
        if not self.calls:
            return {
                "total_cost": 0.0,
                "daily_cost": 0.0,
                "total_calls": 0,
                "total_tokens": {"input": 0, "output": 0},
                "agent_costs": {},
                "recent_calls": []
            }

        # Calculate metrics
        total_cost = self.get_total_cost()
        daily_cost = self.get_daily_cost()
        total_input_tokens = sum(call.input_tokens for call in self.calls)
        total_output_tokens = sum(call.output_tokens for call in self.calls)

        # Agent-specific costs
        agent_costs = {}
        for call in self.calls:
            if call.agent not in agent_costs:
                agent_costs[call.agent] = 0.0
            agent_costs[call.agent] += call.cost

        # Recent calls (last 10)
        recent_calls = sorted(self.calls, key=lambda x: x.timestamp, reverse=True)[:10]

        return {
            "total_cost": round(total_cost, 4),
            "daily_cost": round(daily_cost, 4),
            "daily_limit": self.daily_limit,
            "total_calls": len(self.calls),
            "total_tokens": {
                "input": total_input_tokens,
                "output": total_output_tokens
            },
            "agent_costs": {k: round(v, 4) for k, v in agent_costs.items()},
            "average_cost_per_call": round(total_cost / len(self.calls), 4) if self.calls else 0,
            "recent_calls": [asdict(call) for call in recent_calls]
        }

    def get_daily_breakdown(self, days: int = 7) -> List[Dict]:
        """
        Get cost breakdown for the last N days.

        Args:
            days: Number of days to include

        Returns:
            List of daily cost summaries
        """
        breakdown = []
        today = datetime.now()

        for i in range(days):
            date = today - timedelta(days=i)
            daily_cost = self.get_daily_cost(date)

            # Get calls for this day
            day_start = datetime(date.year, date.month, date.day).timestamp()
            day_end = day_start + 24 * 3600
            daily_calls = [
                call for call in self.calls
                if day_start <= call.timestamp < day_end
            ]

            breakdown.append({
                "date": date.strftime("%Y-%m-%d"),
                "cost": round(daily_cost, 4),
                "calls": len(daily_calls)
            })

        return list(reversed(breakdown))

    def save_to_file(self, filepath: Optional[str] = None) -> str:
        """
        Save cost tracking data to file.

        Args:
            filepath: Path to save file (defaults to data/cost_tracking.json)

        Returns:
            Path to saved file
        """
        if filepath is None:
            filepath = Path(settings.data_dir) / "cost_tracking.json"

        data = {
            "summary": self.get_summary(),
            "daily_breakdown": self.get_daily_breakdown(30),
            "all_calls": [asdict(call) for call in self.calls],
            "export_timestamp": datetime.now().isoformat()
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Cost tracking data saved to {filepath}")
        return str(filepath)

    def load_from_file(self, filepath: Optional[str] = None) -> None:
        """
        Load cost tracking data from file.

        Args:
            filepath: Path to load file from
        """
        if filepath is None:
            filepath = Path(settings.data_dir) / "cost_tracking.json"

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Reconstruct calls
            self.calls = [
                APICall(**call_data) for call_data in data.get("all_calls", [])
            ]

            logger.info(f"Loaded {len(self.calls)} cost records from {filepath}")

        except FileNotFoundError:
            logger.info(f"No existing cost tracking file found at {filepath}")
        except Exception as e:
            logger.error(f"Error loading cost tracking data: {e}")


# Global cost tracker instance
cost_tracker = CostTracker()

# Load existing data on startup
try:
    cost_tracker.load_from_file()
except Exception as e:
    logger.warning(f"Could not load existing cost data: {e}")