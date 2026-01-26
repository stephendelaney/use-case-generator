"""
BPMN 2.0 XML parser.
Parses BPMN XML files and extracts elements according to BPMN 2.0 specification.
"""

import logging
from lxml import etree
from typing import Optional
from bpmn_parser.models import (
    BPMNProcess, Activity, Participant, Lane, Gateway, Event,
    SequenceFlow, MessageFlow, DataAssociation, DataObject,
    EventType, GatewayType
)
from config import BPMN_NAMESPACE

logger = logging.getLogger(__name__)


class BPMNParser:
    """Parser for BPMN 2.0 XML files."""
    
    def __init__(self):
        self.ns = BPMN_NAMESPACE
        self.tree = None
        self.root = None
    
    def parse_file(self, filepath: str) -> BPMNProcess:
        """
        Parse a BPMN XML file and return a BPMNProcess object.
        
        Args:
            filepath: Path to the BPMN XML file
            
        Returns:
            BPMNProcess: Parsed BPMN process
        """
        logger.info(f"Parsing BPMN file: {filepath}")
        
        try:
            self.tree = etree.parse(filepath)
            self.root = self.tree.getroot()
        except Exception as e:
            logger.error(f"Error parsing XML file: {e}")
            raise
        
        # Create process object
        process_element = self.root.find('.//bpmn:process', self.ns)
        if process_element is None:
            logger.warning("No process element found in BPMN file")
            process_id = "default"
            process_name = "Unnamed Process"
        else:
            process_id = process_element.get('id', 'default')
            process_name = process_element.get('name', 'Unnamed Process')
        
        bpmn_process = BPMNProcess(id=process_id, name=process_name)
        
        # Parse all elements
        self._parse_participants(bpmn_process)
        self._parse_lanes(bpmn_process)
        self._parse_data_objects(bpmn_process)
        self._parse_events(bpmn_process)
        self._parse_gateways(bpmn_process)
        self._parse_activities(bpmn_process)
        self._parse_sequence_flows(bpmn_process)
        self._parse_message_flows(bpmn_process)
        self._parse_data_associations(bpmn_process)
        
        # Link activities to their flows
        self._link_activity_connections(bpmn_process)
        
        logger.info(f"Parsed {len(bpmn_process.activities)} activities, "
                   f"{len(bpmn_process.participants)} participants")
        
        return bpmn_process
    
    def _parse_participants(self, process: BPMNProcess):
        """Parse participant (pool) elements."""
        participants = self.root.findall('.//bpmn:participant', self.ns)
        for p in participants:
            participant = Participant(
                id=p.get('id', ''),
                name=p.get('name', ''),
                process_ref=p.get('processRef')
            )
            process.participants.append(participant)
            logger.debug(f"Found participant: {participant.name}")
    
    def _parse_lanes(self, process: BPMNProcess):
        """Parse lane elements."""
        lanes = self.root.findall('.//bpmn:lane', self.ns)
        for l in lanes:
            lane = Lane(
                id=l.get('id', ''),
                name=l.get('name', '')
            )
            process.lanes.append(lane)
            logger.debug(f"Found lane: {lane.name}")
    
    def _parse_data_objects(self, process: BPMNProcess):
        """Parse data object elements."""
        data_objects = self.root.findall('.//bpmn:dataObject', self.ns)
        data_object_refs = self.root.findall('.//bpmn:dataObjectReference', self.ns)
        
        for do in data_objects + data_object_refs:
            data_obj = DataObject(
                id=do.get('id', ''),
                name=do.get('name', '')
            )
            process.data_objects.append(data_obj)
            logger.debug(f"Found data object: {data_obj.name}")
    
    def _parse_events(self, process: BPMNProcess):
        """Parse event elements."""
        event_types = {
            'startEvent': EventType.START,
            'endEvent': EventType.END,
            'intermediateThrowEvent': EventType.INTERMEDIATE,
            'intermediateCatchEvent': EventType.INTERMEDIATE,
        }
        
        for event_tag, event_type in event_types.items():
            events = self.root.findall(f'.//bpmn:{event_tag}', self.ns)
            for e in events:
                # Check for specific event subtypes
                if e.find('.//bpmn:messageEventDefinition', self.ns) is not None:
                    evt_type = EventType.MESSAGE
                elif e.find('.//bpmn:timerEventDefinition', self.ns) is not None:
                    evt_type = EventType.TIMER
                elif e.find('.//bpmn:errorEventDefinition', self.ns) is not None:
                    evt_type = EventType.ERROR
                elif e.find('.//bpmn:signalEventDefinition', self.ns) is not None:
                    evt_type = EventType.SIGNAL
                else:
                    evt_type = event_type
                
                event = Event(
                    id=e.get('id', ''),
                    name=e.get('name', ''),
                    event_type=evt_type
                )
                
                # Get incoming and outgoing flows
                for incoming in e.findall('.//bpmn:incoming', self.ns):
                    if incoming.text:
                        event.incoming_flows.append(incoming.text)
                for outgoing in e.findall('.//bpmn:outgoing', self.ns):
                    if outgoing.text:
                        event.outgoing_flows.append(outgoing.text)
                
                process.events.append(event)
                logger.debug(f"Found event: {event.name} ({event.event_type.value})")
    
    def _parse_gateways(self, process: BPMNProcess):
        """Parse gateway elements."""
        gateway_types = {
            'exclusiveGateway': GatewayType.EXCLUSIVE,
            'parallelGateway': GatewayType.PARALLEL,
            'inclusiveGateway': GatewayType.INCLUSIVE,
            'eventBasedGateway': GatewayType.EVENT_BASED,
            'complexGateway': GatewayType.COMPLEX,
        }
        
        for gateway_tag, gateway_type in gateway_types.items():
            gateways = self.root.findall(f'.//bpmn:{gateway_tag}', self.ns)
            for g in gateways:
                gateway = Gateway(
                    id=g.get('id', ''),
                    name=g.get('name', ''),
                    gateway_type=gateway_type
                )
                
                # Get incoming and outgoing flows
                for incoming in g.findall('.//bpmn:incoming', self.ns):
                    if incoming.text:
                        gateway.incoming_flows.append(incoming.text)
                for outgoing in g.findall('.//bpmn:outgoing', self.ns):
                    if outgoing.text:
                        gateway.outgoing_flows.append(outgoing.text)
                
                process.gateways.append(gateway)
                logger.debug(f"Found gateway: {gateway.name} ({gateway.gateway_type.value})")
    
    def _parse_activities(self, process: BPMNProcess):
        """Parse activity elements (tasks, sub-processes, etc.)."""
        activity_types = [
            'task', 'userTask', 'serviceTask', 'sendTask', 'receiveTask',
            'manualTask', 'businessRuleTask', 'scriptTask', 'subProcess',
            'callActivity'
        ]
        
        for activity_type in activity_types:
            activities = self.root.findall(f'.//bpmn:{activity_type}', self.ns)
            for a in activities:
                activity = Activity(
                    id=a.get('id', ''),
                    name=a.get('name', ''),
                    activity_type=activity_type
                )
                
                # Get incoming and outgoing flows
                for incoming in a.findall('.//bpmn:incoming', self.ns):
                    if incoming.text:
                        activity.incoming_flows.append(incoming.text)
                for outgoing in a.findall('.//bpmn:outgoing', self.ns):
                    if outgoing.text:
                        activity.outgoing_flows.append(outgoing.text)
                
                process.activities.append(activity)
                logger.debug(f"Found activity: {activity.name} ({activity.activity_type})")
    
    def _parse_sequence_flows(self, process: BPMNProcess):
        """Parse sequence flow elements."""
        flows = self.root.findall('.//bpmn:sequenceFlow', self.ns)
        for f in flows:
            condition_elem = f.find('.//bpmn:conditionExpression', self.ns)
            condition = condition_elem.text if condition_elem is not None else None
            
            flow = SequenceFlow(
                id=f.get('id', ''),
                name=f.get('name', ''),
                source_ref=f.get('sourceRef', ''),
                target_ref=f.get('targetRef', ''),
                condition_expression=condition
            )
            process.sequence_flows.append(flow)
            logger.debug(f"Found sequence flow: {flow.source_ref} -> {flow.target_ref}")
    
    def _parse_message_flows(self, process: BPMNProcess):
        """Parse message flow elements."""
        flows = self.root.findall('.//bpmn:messageFlow', self.ns)
        for f in flows:
            flow = MessageFlow(
                id=f.get('id', ''),
                name=f.get('name', ''),
                source_ref=f.get('sourceRef', ''),
                target_ref=f.get('targetRef', ''),
                message_ref=f.get('messageRef')
            )
            process.message_flows.append(flow)
            logger.debug(f"Found message flow: {flow.source_ref} -> {flow.target_ref}")
    
    def _parse_data_associations(self, process: BPMNProcess):
        """Parse data input/output associations."""
        # Data input associations
        input_assocs = self.root.findall('.//bpmn:dataInputAssociation', self.ns)
        for da in input_assocs:
            source = da.find('.//bpmn:sourceRef', self.ns)
            target = da.find('.//bpmn:targetRef', self.ns)
            
            if source is not None and target is not None:
                assoc = DataAssociation(
                    id=da.get('id', ''),
                    source_ref=source.text if source.text else '',
                    target_ref=target.text if target.text else ''
                )
                process.data_associations.append(assoc)
        
        # Data output associations
        output_assocs = self.root.findall('.//bpmn:dataOutputAssociation', self.ns)
        for da in output_assocs:
            source = da.find('.//bpmn:sourceRef', self.ns)
            target = da.find('.//bpmn:targetRef', self.ns)
            
            if source is not None and target is not None:
                assoc = DataAssociation(
                    id=da.get('id', ''),
                    source_ref=source.text if source.text else '',
                    target_ref=target.text if target.text else ''
                )
                process.data_associations.append(assoc)
    
    def _link_activity_connections(self, process: BPMNProcess):
        """Link activities to their message flows and data associations."""
        # Link message flows to activities
        for msg_flow in process.message_flows:
            # Find source activity
            for activity in process.activities:
                if activity.id == msg_flow.source_ref:
                    activity.outgoing_messages.append(msg_flow.id)
                if activity.id == msg_flow.target_ref:
                    activity.incoming_messages.append(msg_flow.id)
        
        # Link data associations to activities
        for data_assoc in process.data_associations:
            # Check if target is an activity (data input)
            for activity in process.activities:
                if activity.id == data_assoc.target_ref or \
                   data_assoc.target_ref.startswith(activity.id):
                    activity.incoming_data.append(data_assoc.id)
                if activity.id == data_assoc.source_ref or \
                   data_assoc.source_ref.startswith(activity.id):
                    activity.outgoing_data.append(data_assoc.id)
