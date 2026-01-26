"""
Data models for BPMN elements.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class EventType(Enum):
    """Types of BPMN events."""
    START = "start"
    END = "end"
    INTERMEDIATE = "intermediate"
    MESSAGE = "message"
    TIMER = "timer"
    ERROR = "error"
    SIGNAL = "signal"


class GatewayType(Enum):
    """Types of BPMN gateways."""
    EXCLUSIVE = "exclusive"
    PARALLEL = "parallel"
    INCLUSIVE = "inclusive"
    EVENT_BASED = "eventBased"
    COMPLEX = "complex"


@dataclass
class BPMNElement:
    """Base class for BPMN elements."""
    id: str
    name: str = ""


@dataclass
class Activity(BPMNElement):
    """Represents a BPMN activity (task, sub-process, etc.)."""
    activity_type: str = "task"  # task, subProcess, callActivity, etc.
    participant_ref: Optional[str] = None  # Reference to participant/lane
    
    # Incoming and outgoing connections
    incoming_flows: List[str] = field(default_factory=list)
    outgoing_flows: List[str] = field(default_factory=list)
    incoming_messages: List[str] = field(default_factory=list)
    outgoing_messages: List[str] = field(default_factory=list)
    incoming_data: List[str] = field(default_factory=list)
    outgoing_data: List[str] = field(default_factory=list)


@dataclass
class Participant(BPMNElement):
    """Represents a BPMN participant (pool)."""
    process_ref: Optional[str] = None


@dataclass
class Lane(BPMNElement):
    """Represents a BPMN lane."""
    participant_ref: Optional[str] = None


@dataclass
class Gateway(BPMNElement):
    """Represents a BPMN gateway."""
    gateway_type: GatewayType = GatewayType.EXCLUSIVE
    incoming_flows: List[str] = field(default_factory=list)
    outgoing_flows: List[str] = field(default_factory=list)


@dataclass
class Event(BPMNElement):
    """Represents a BPMN event."""
    event_type: EventType = EventType.START
    incoming_flows: List[str] = field(default_factory=list)
    outgoing_flows: List[str] = field(default_factory=list)


@dataclass
class SequenceFlow(BPMNElement):
    """Represents a BPMN sequence flow."""
    source_ref: str = ""
    target_ref: str = ""
    condition_expression: Optional[str] = None


@dataclass
class MessageFlow(BPMNElement):
    """Represents a BPMN message flow."""
    source_ref: str = ""
    target_ref: str = ""
    message_ref: Optional[str] = None


@dataclass
class DataAssociation(BPMNElement):
    """Represents a BPMN data association."""
    source_ref: str = ""
    target_ref: str = ""


@dataclass
class DataObject(BPMNElement):
    """Represents a BPMN data object."""
    pass


@dataclass
class BPMNProcess:
    """Represents a complete BPMN process."""
    id: str
    name: str = ""
    activities: List[Activity] = field(default_factory=list)
    participants: List[Participant] = field(default_factory=list)
    lanes: List[Lane] = field(default_factory=list)
    gateways: List[Gateway] = field(default_factory=list)
    events: List[Event] = field(default_factory=list)
    sequence_flows: List[SequenceFlow] = field(default_factory=list)
    message_flows: List[MessageFlow] = field(default_factory=list)
    data_associations: List[DataAssociation] = field(default_factory=list)
    data_objects: List[DataObject] = field(default_factory=list)
    
    def get_element_by_id(self, element_id: str) -> Optional[BPMNElement]:
        """Find any BPMN element by ID."""
        all_elements = (
            self.activities + self.participants + self.lanes +
            self.gateways + self.events + self.sequence_flows +
            self.message_flows + self.data_associations + self.data_objects
        )
        for element in all_elements:
            if element.id == element_id:
                return element
        return None
