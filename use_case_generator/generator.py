"""
Use Case Generator.
Transforms BPMN models into Use Case models following the rules from the research paper.
"""

import logging
from typing import Dict, List, Optional
from bpmn_parser.models import (
    BPMNProcess, Activity, SequenceFlow, MessageFlow,
    DataAssociation, EventType, GatewayType
)
from use_case_generator.models import UseCase, Actor, UseCaseModel
from utils import format_use_case_name, format_actor_name

logger = logging.getLogger(__name__)


class UseCaseGenerator:
    """
    Generates Use Case models from BPMN models.
    
    Implements transformation rules from the research paper:
    - Rule 1: Each activity → one use case
    - Rule 2: Each participant → one actor  
    - Rule 3: Connections → use case descriptions
    """
    
    def __init__(self):
        self.bpmn_process: Optional[BPMNProcess] = None
        self.use_case_model: Optional[UseCaseModel] = None
        self.participant_map: Dict[str, Actor] = {}
    
    def generate(self, bpmn_process: BPMNProcess) -> UseCaseModel:
        """
        Generate a Use Case model from a BPMN process.
        
        Args:
            bpmn_process: Parsed BPMN process
            
        Returns:
            UseCaseModel: Generated use case model
        """
        logger.info(f"Generating use cases for process: {bpmn_process.name}")
        
        self.bpmn_process = bpmn_process
        self.use_case_model = UseCaseModel(name=bpmn_process.name)
        
        # Step 1: Create actors from participants (Rule 2)
        self._create_actors()
        
        # Step 2: Create use cases from activities (Rule 1)
        self._create_use_cases()
        
        # Step 3: Generate use case descriptions from connections (Rule 3)
        self._generate_descriptions()
        
        logger.info(f"Generated {len(self.use_case_model.use_cases)} use cases, "
                   f"{len(self.use_case_model.actors)} actors")
        
        return self.use_case_model
    
    def _create_actors(self):
        """Create actors from BPMN participants (Rule 2)."""
        for participant in self.bpmn_process.participants:
            actor = Actor(
                id=participant.id,
                name=format_actor_name(participant.name)
            )
            self.use_case_model.add_actor(actor)
            self.participant_map[participant.id] = actor
            logger.debug(f"Created actor: {actor.name}")
        
        # Also create actors from lanes if no participants
        if not self.bpmn_process.participants:
            for lane in self.bpmn_process.lanes:
                actor = Actor(
                    id=lane.id,
                    name=format_actor_name(lane.name)
                )
                self.use_case_model.add_actor(actor)
                self.participant_map[lane.id] = actor
                logger.debug(f"Created actor from lane: {actor.name}")
    
    def _create_use_cases(self):
        """Create use cases from BPMN activities (Rule 1)."""
        for activity in self.bpmn_process.activities:
            use_case = UseCase(
                id=activity.id,
                name=format_use_case_name(activity.name)
            )
            
            # Try to determine which actor(s) perform this use case
            # This can be from participant references or by analyzing flows
            if activity.participant_ref and activity.participant_ref in self.participant_map:
                use_case.add_actor(self.participant_map[activity.participant_ref])
            
            self.use_case_model.add_use_case(use_case)
            logger.debug(f"Created use case: {use_case.name}")
    
    def _generate_descriptions(self):
        """Generate use case descriptions from BPMN connections (Rule 3)."""
        for use_case in self.use_case_model.use_cases:
            # Find the corresponding activity
            activity = self._find_activity_by_id(use_case.id)
            if not activity:
                continue
            
            # Process triggers from start events
            self._process_triggers(use_case, activity)
            
            # Process pre-conditions from gateways and sequence flows
            self._process_preconditions(use_case, activity)
            
            # Process scenario from message flows
            self._process_message_flows(use_case, activity)
            
            # Process scenario from data associations
            self._process_data_associations(use_case, activity)
            
            # Infer actors from message flows if not already set
            self._infer_actors_from_messages(use_case, activity)
    
    def _process_triggers(self, use_case: UseCase, activity: Activity):
        """Extract triggers from start events connected to the activity."""
        for flow_id in activity.incoming_flows:
            flow = self._find_sequence_flow_by_id(flow_id)
            if not flow:
                continue
            
            # Check if source is a start event
            source_event = next(
                (e for e in self.bpmn_process.events 
                 if e.id == flow.source_ref and e.event_type == EventType.START),
                None
            )
            
            if source_event:
                if source_event.event_type == EventType.TIMER:
                    trigger = f"The time-date {source_event.name} is reached."
                elif source_event.event_type == EventType.MESSAGE:
                    trigger = f"Message '{source_event.name}' is received."
                elif source_event.name:
                    trigger = source_event.name
                else:
                    trigger = "Process starts."
                
                use_case.trigger = trigger
                logger.debug(f"Set trigger for '{use_case.name}': {trigger}")
                break
    
    def _process_preconditions(self, use_case: UseCase, activity: Activity):
        """Extract pre-conditions from gateways and conditional flows."""
        for flow_id in activity.incoming_flows:
            flow = self._find_sequence_flow_by_id(flow_id)
            if not flow:
                continue
            
            # Check if source is a gateway
            source_gateway = next(
                (g for g in self.bpmn_process.gateways if g.id == flow.source_ref),
                None
            )
            
            if source_gateway:
                # Create pre-condition from gateway
                if flow.name:
                    # Use flow name as condition
                    condition = f"The {source_gateway.name or 'decision'} is {flow.name}."
                elif flow.condition_expression:
                    condition = f"{flow.condition_expression}"
                elif source_gateway.name:
                    condition = f"The {source_gateway.name} condition is met."
                else:
                    continue
                
                use_case.add_pre_condition(condition)
                logger.debug(f"Added pre-condition for '{use_case.name}': {condition}")
            
            # Check if there's a completing activity before this one
            source_activity = self._find_activity_by_id(flow.source_ref)
            if source_activity and source_activity != activity:
                # This creates a dependency
                condition = f"{source_activity.name} has been completed."
                use_case.add_pre_condition(condition)
    
    def _process_message_flows(self, use_case: UseCase, activity: Activity):
        """Process message flows to generate scenario steps."""
        # Incoming message flows
        for msg_flow_id in activity.incoming_messages:
            msg_flow = self._find_message_flow_by_id(msg_flow_id)
            if not msg_flow:
                continue
            
            # Find source participant
            source_participant = self._find_participant_for_element(msg_flow.source_ref)
            if source_participant:
                actor = self.participant_map.get(source_participant.id)
                if actor:
                    use_case.add_actor(actor)
                    step = f"Receives {msg_flow.name or 'information'} from {source_participant.name}."
                    use_case.add_scenario_step(step)
                    logger.debug(f"Added scenario step for '{use_case.name}': {step}")
        
        # Outgoing message flows
        for msg_flow_id in activity.outgoing_messages:
            msg_flow = self._find_message_flow_by_id(msg_flow_id)
            if not msg_flow:
                continue
            
            # Find target participant
            target_participant = self._find_participant_for_element(msg_flow.target_ref)
            if target_participant:
                actor = self.participant_map.get(target_participant.id)
                if actor:
                    use_case.add_actor(actor)
                    step = f"Sends {msg_flow.name or 'information'} to {target_participant.name}."
                    use_case.add_scenario_step(step)
                    logger.debug(f"Added scenario step for '{use_case.name}': {step}")
    
    def _process_data_associations(self, use_case: UseCase, activity: Activity):
        """Process data associations to generate scenario steps."""
        # Incoming data associations (reads data)
        for data_assoc_id in activity.incoming_data:
            data_assoc = self._find_data_association_by_id(data_assoc_id)
            if not data_assoc:
                continue
            
            # Find source data object
            data_obj = self._find_data_object_by_id(data_assoc.source_ref)
            if data_obj:
                step = f"Reads information from {data_obj.name}."
                use_case.add_scenario_step(step)
                logger.debug(f"Added scenario step for '{use_case.name}': {step}")
        
        # Outgoing data associations (writes data)
        for data_assoc_id in activity.outgoing_data:
            data_assoc = self._find_data_association_by_id(data_assoc_id)
            if not data_assoc:
                continue
            
            # Find target data object
            data_obj = self._find_data_object_by_id(data_assoc.target_ref)
            if data_obj:
                step = f"Sends {data_obj.name}."
                use_case.add_scenario_step(step)
                logger.debug(f"Added scenario step for '{use_case.name}': {step}")
    
    def _infer_actors_from_messages(self, use_case: UseCase, activity: Activity):
        """Infer which actors are involved based on message flows."""
        # If no actors assigned yet, try to infer from message flows
        if not use_case.actors:
            # Look at incoming and outgoing message flows
            for msg_flow_id in activity.incoming_messages + activity.outgoing_messages:
                msg_flow = self._find_message_flow_by_id(msg_flow_id)
                if not msg_flow:
                    continue
                
                # Check both source and target
                for element_id in [msg_flow.source_ref, msg_flow.target_ref]:
                    participant = self._find_participant_for_element(element_id)
                    if participant and participant.id in self.participant_map:
                        use_case.add_actor(self.participant_map[participant.id])
    
    # Helper methods to find elements
    
    def _find_activity_by_id(self, activity_id: str) -> Optional[Activity]:
        """Find an activity by ID."""
        return next((a for a in self.bpmn_process.activities if a.id == activity_id), None)
    
    def _find_sequence_flow_by_id(self, flow_id: str) -> Optional[SequenceFlow]:
        """Find a sequence flow by ID."""
        return next((f for f in self.bpmn_process.sequence_flows if f.id == flow_id), None)
    
    def _find_message_flow_by_id(self, flow_id: str) -> Optional[MessageFlow]:
        """Find a message flow by ID."""
        return next((f for f in self.bpmn_process.message_flows if f.id == flow_id), None)
    
    def _find_data_association_by_id(self, assoc_id: str) -> Optional[DataAssociation]:
        """Find a data association by ID."""
        return next((da for da in self.bpmn_process.data_associations if da.id == assoc_id), None)
    
    def _find_data_object_by_id(self, obj_id: str) -> Optional['DataObject']:
        """Find a data object by ID."""
        return next((do for do in self.bpmn_process.data_objects if do.id == obj_id), None)
    
    def _find_participant_for_element(self, element_id: str):
        """Find which participant owns a given element."""
        # First check if the element itself is a participant
        for participant in self.bpmn_process.participants:
            if participant.id == element_id:
                return participant
        
        # Check if element is an activity with participant reference
        activity = self._find_activity_by_id(element_id)
        if activity and activity.participant_ref:
            return next(
                (p for p in self.bpmn_process.participants 
                 if p.id == activity.participant_ref),
                None
            )
        
        # Could also check lanes, but for now return None
        return None
