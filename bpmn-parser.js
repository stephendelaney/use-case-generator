/**
 * BPMN Parser - Browser-based XML parser for BPMN 2.0 files
 */

class BPMNParser {
    constructor() {
        this.ns = {
            bpmn: 'http://www.omg.org/spec/BPMN/20100524/MODEL',
            bpmndi: 'http://www.omg.org/spec/BPMN/20100524/DI'
        };
    }

    parseFile(xmlString) {
        const parser = new DOMParser();
        const xmlDoc = parser.parseFromString(xmlString, 'text/xml');

        const parserError = xmlDoc.querySelector('parsererror');
        if (parserError) {
            throw new Error('Invalid XML: ' + parserError.textContent);
        }

        const process = this.extractProcess(xmlDoc);
        return process;
    }

    extractProcess(xmlDoc) {
        const processElement = this.getElementByTagName(xmlDoc, 'process');
        const processId = processElement?.getAttribute('id') || 'default';
        const processName = processElement?.getAttribute('name') || 'Unnamed Process';

        const bpmnProcess = {
            id: processId,
            name: processName,
            participants: [],
            lanes: [],
            activities: [],
            events: [],
            gateways: [],
            sequenceFlows: [],
            messageFlows: [],
            dataObjects: [],
            dataAssociations: []
        };

        this.parseParticipants(xmlDoc, bpmnProcess);
        this.parseLanes(xmlDoc, bpmnProcess);
        this.parseDataObjects(xmlDoc, bpmnProcess);
        this.parseEvents(xmlDoc, bpmnProcess);
        this.parseGateways(xmlDoc, bpmnProcess);
        this.parseActivities(xmlDoc, bpmnProcess);
        this.parseSequenceFlows(xmlDoc, bpmnProcess);
        this.parseMessageFlows(xmlDoc, bpmnProcess);
        this.parseDataAssociations(xmlDoc, bpmnProcess);
        this.linkActivityConnections(bpmnProcess);

        return bpmnProcess;
    }

    getElementByTagName(doc, tagName) {
        return doc.getElementsByTagNameNS(this.ns.bpmn, tagName)[0];
    }

    getElementsByTagName(doc, tagName) {
        return Array.from(doc.getElementsByTagNameNS(this.ns.bpmn, tagName));
    }

    parseParticipants(xmlDoc, process) {
        const participants = this.getElementsByTagName(xmlDoc, 'participant');
        participants.forEach(p => {
            process.participants.push({
                id: p.getAttribute('id'),
                name: p.getAttribute('name') || 'Unnamed Participant',
                processRef: p.getAttribute('processRef')
            });
        });
    }

    parseLanes(xmlDoc, process) {
        const lanes = this.getElementsByTagName(xmlDoc, 'lane');
        lanes.forEach(l => {
            process.lanes.push({
                id: l.getAttribute('id'),
                name: l.getAttribute('name') || 'Unnamed Lane'
            });
        });
    }

    parseDataObjects(xmlDoc, process) {
        const dataObjects = [
            ...this.getElementsByTagName(xmlDoc, 'dataObject'),
            ...this.getElementsByTagName(xmlDoc, 'dataObjectReference')
        ];
        dataObjects.forEach(d => {
            process.dataObjects.push({
                id: d.getAttribute('id'),
                name: d.getAttribute('name') || 'Unnamed Data'
            });
        });
    }

    parseEvents(xmlDoc, process) {
        const eventTypes = {
            'startEvent': 'start',
            'endEvent': 'end',
            'intermediateThrowEvent': 'intermediate',
            'intermediateCatchEvent': 'intermediate'
        };

        Object.entries(eventTypes).forEach(([tagName, eventType]) => {
            const events = this.getElementsByTagName(xmlDoc, tagName);
            events.forEach(e => {
                const event = {
                    id: e.getAttribute('id'),
                    name: e.getAttribute('name') || '',
                    eventType: eventType,
                    incomingFlows: this.getFlowRefs(e, 'incoming'),
                    outgoingFlows: this.getFlowRefs(e, 'outgoing')
                };

                if (e.getElementsByTagNameNS(this.ns.bpmn, 'messageEventDefinition').length > 0) {
                    event.eventType = 'message';
                } else if (e.getElementsByTagNameNS(this.ns.bpmn, 'timerEventDefinition').length > 0) {
                    event.eventType = 'timer';
                } else if (e.getElementsByTagNameNS(this.ns.bpmn, 'errorEventDefinition').length > 0) {
                    event.eventType = 'error';
                } else if (e.getElementsByTagNameNS(this.ns.bpmn, 'signalEventDefinition').length > 0) {
                    event.eventType = 'signal';
                }

                process.events.push(event);
            });
        });
    }

    parseGateways(xmlDoc, process) {
        const gatewayTypes = {
            'exclusiveGateway': 'exclusive',
            'parallelGateway': 'parallel',
            'inclusiveGateway': 'inclusive',
            'eventBasedGateway': 'eventBased',
            'complexGateway': 'complex'
        };

        Object.entries(gatewayTypes).forEach(([tagName, gatewayType]) => {
            const gateways = this.getElementsByTagName(xmlDoc, tagName);
            gateways.forEach(g => {
                process.gateways.push({
                    id: g.getAttribute('id'),
                    name: g.getAttribute('name') || '',
                    gatewayType: gatewayType,
                    incomingFlows: this.getFlowRefs(g, 'incoming'),
                    outgoingFlows: this.getFlowRefs(g, 'outgoing')
                });
            });
        });
    }

    parseActivities(xmlDoc, process) {
        const activityTypes = [
            'task', 'userTask', 'serviceTask', 'sendTask', 'receiveTask',
            'manualTask', 'businessRuleTask', 'scriptTask', 'subProcess', 'callActivity'
        ];

        activityTypes.forEach(activityType => {
            const activities = this.getElementsByTagName(xmlDoc, activityType);
            activities.forEach(a => {
                const activity = {
                    id: a.getAttribute('id'),
                    name: a.getAttribute('name') || 'Unnamed Activity',
                    activityType: activityType,
                    incomingFlows: this.getFlowRefs(a, 'incoming'),
                    outgoingFlows: this.getFlowRefs(a, 'outgoing'),
                    incomingMessages: [],
                    outgoingMessages: [],
                    incomingData: [],
                    outgoingData: [],
                    participantRef: null
                };

                const laneRefs = a.getElementsByTagNameNS(this.ns.bpmn, 'laneRef');
                if (laneRefs.length > 0) {
                    activity.participantRef = laneRefs[0].textContent;
                }

                process.activities.push(activity);
            });
        });
    }

    parseSequenceFlows(xmlDoc, process) {
        const flows = this.getElementsByTagName(xmlDoc, 'sequenceFlow');
        flows.forEach(f => {
            const conditionElem = f.getElementsByTagNameNS(this.ns.bpmn, 'conditionExpression')[0];
            process.sequenceFlows.push({
                id: f.getAttribute('id'),
                name: f.getAttribute('name') || '',
                sourceRef: f.getAttribute('sourceRef'),
                targetRef: f.getAttribute('targetRef'),
                conditionExpression: conditionElem ? conditionElem.textContent : null
            });
        });
    }

    parseMessageFlows(xmlDoc, process) {
        const flows = this.getElementsByTagName(xmlDoc, 'messageFlow');
        flows.forEach(f => {
            process.messageFlows.push({
                id: f.getAttribute('id'),
                name: f.getAttribute('name') || '',
                sourceRef: f.getAttribute('sourceRef'),
                targetRef: f.getAttribute('targetRef'),
                messageRef: f.getAttribute('messageRef')
            });
        });
    }

    parseDataAssociations(xmlDoc, process) {
        const inputAssocs = this.getElementsByTagName(xmlDoc, 'dataInputAssociation');
        const outputAssocs = this.getElementsByTagName(xmlDoc, 'dataOutputAssociation');

        [...inputAssocs, ...outputAssocs].forEach(da => {
            const sourceRef = da.getElementsByTagNameNS(this.ns.bpmn, 'sourceRef')[0];
            const targetRef = da.getElementsByTagNameNS(this.ns.bpmn, 'targetRef')[0];

            if (sourceRef && targetRef) {
                process.dataAssociations.push({
                    id: da.getAttribute('id') || `assoc_${Math.random().toString(36).substr(2, 9)}`,
                    sourceRef: sourceRef.textContent,
                    targetRef: targetRef.textContent
                });
            }
        });
    }

    linkActivityConnections(process) {
        process.messageFlows.forEach(msgFlow => {
            process.activities.forEach(activity => {
                if (activity.id === msgFlow.sourceRef) {
                    activity.outgoingMessages.push(msgFlow.id);
                }
                if (activity.id === msgFlow.targetRef) {
                    activity.incomingMessages.push(msgFlow.id);
                }
            });
        });

        process.dataAssociations.forEach(dataAssoc => {
            process.activities.forEach(activity => {
                if (activity.id === dataAssoc.targetRef || dataAssoc.targetRef.startsWith(activity.id)) {
                    activity.incomingData.push(dataAssoc.id);
                }
                if (activity.id === dataAssoc.sourceRef || dataAssoc.sourceRef.startsWith(activity.id)) {
                    activity.outgoingData.push(dataAssoc.id);
                }
            });
        });

        process.activities.forEach(activity => {
            const participant = this.findParticipantForActivity(process, activity);
            if (participant) {
                activity.participantRef = participant.id;
            }
        });
    }

    findParticipantForActivity(process, activity) {
        if (activity.participantRef) {
            return process.participants.find(p => p.id === activity.participantRef) ||
                   process.lanes.find(l => l.id === activity.participantRef);
        }
        return null;
    }

    getFlowRefs(element, type) {
        const flows = element.getElementsByTagNameNS(this.ns.bpmn, type);
        return Array.from(flows).map(f => f.textContent).filter(Boolean);
    }
}
