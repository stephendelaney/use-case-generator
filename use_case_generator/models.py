"""
Data models for Use Case elements.
"""

from dataclasses import dataclass, field
from typing import List, Set


@dataclass
class Actor:
    """Represents a use case actor."""
    id: str
    name: str
    
    def __hash__(self):
        return hash(self.id)
    
    def __eq__(self, other):
        if isinstance(other, Actor):
            return self.id == other.id
        return False


@dataclass
class UseCase:
    """Represents a use case with all its components."""
    id: str
    name: str
    actors: Set[Actor] = field(default_factory=set)
    trigger: str = ""
    pre_conditions: List[str] = field(default_factory=list)
    scenario: List[str] = field(default_factory=list)
    post_conditions: List[str] = field(default_factory=list)
    
    def add_actor(self, actor: Actor):
        """Add an actor to this use case."""
        self.actors.add(actor)
    
    def add_pre_condition(self, condition: str):
        """Add a pre-condition."""
        if condition and condition not in self.pre_conditions:
            self.pre_conditions.append(condition)
    
    def add_scenario_step(self, step: str):
        """Add a scenario step."""
        if step and step not in self.scenario:
            self.scenario.append(step)
    
    def add_post_condition(self, condition: str):
        """Add a post-condition."""
        if condition and condition not in self.post_conditions:
            self.post_conditions.append(condition)
    
    def to_text(self) -> str:
        """Convert use case to formatted text."""
        lines = []
        lines.append(f"Use Case name: {self.name}")
        
        if self.actors:
            actor_names = ", ".join([a.name for a in self.actors])
            lines.append(f"Actors: {actor_names}")
        
        if self.trigger:
            lines.append(f"Trigger: {self.trigger}")
        
        if self.pre_conditions:
            lines.append(f"Pre-condition: {' and '.join(self.pre_conditions)}")
        
        if self.scenario:
            lines.append("Scenario:")
            for step in self.scenario:
                lines.append(f"  {step}")
        
        if self.post_conditions:
            lines.append(f"Post-condition: {' and '.join(self.post_conditions)}")
        
        return "\n".join(lines)


@dataclass
class UseCaseModel:
    """Represents a complete use case model."""
    name: str
    use_cases: List[UseCase] = field(default_factory=list)
    actors: Set[Actor] = field(default_factory=set)
    
    def add_use_case(self, use_case: UseCase):
        """Add a use case to the model."""
        self.use_cases.append(use_case)
        # Also add all actors from this use case
        self.actors.update(use_case.actors)
    
    def add_actor(self, actor: Actor):
        """Add an actor to the model."""
        self.actors.add(actor)
    
    def get_actor_by_id(self, actor_id: str) -> Actor:
        """Get or create an actor by ID."""
        for actor in self.actors:
            if actor.id == actor_id:
                return actor
        # Create new actor if not found
        actor = Actor(id=actor_id, name=actor_id)
        self.actors.add(actor)
        return actor
    
    def to_text(self) -> str:
        """Convert the entire model to formatted text."""
        lines = []
        lines.append(f"=== Use Case Model: {self.name} ===\n")
        
        for i, uc in enumerate(self.use_cases, 1):
            lines.append(f"\n--- Use Case {i} ---")
            lines.append(uc.to_text())
        
        return "\n".join(lines)
