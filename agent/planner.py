"""
planner.py — AI Career Planning and Roadmap Generation
"""
from typing import Dict
from agent.reasoning import ReasoningEngine

class CareerPlanner:
    def __init__(self, reasoning: ReasoningEngine):
        self.reasoning = reasoning

    def generate_roadmap(self, goal: str, profile: Dict) -> Dict:
        return self.reasoning.generate_career_roadmap(goal, profile)
