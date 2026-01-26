/**
 * Use Case Generator - Transforms BPMN models into Use Case models
 * Based on research by Estrela Cruz et al.
 */

class UseCaseGenerator {
    constructor() {
        this.bpmnProcess = null;
        this.useCaseModel = null;
        this.participantMap = new Map();
    }

    generate(bpmnProcess) {
        this.bpmnProcess = bpmnProcess;
        this.useCaseModel = {
            name: bpmnProcess.name,
            actors: [],
            useCases: []
        };

        this.createActors();
        this.createUseCases();
        this.generateDescriptions();

        return this.useCaseModel;
    }

    createActors() {
        this.bpmnProcess.participants.forEach(participant => {
            const actor = {
                id: participant.id,
                name: this.formatActorName(participant.name)
            };
            this.useCaseModel.actors.push(actor);
            this.participantMap.set(participant.id, actor);
        });

        if (this.bpmnProcess.participants.length === 0) {
            this.bpmnProcess.lanes.forEach(lane => {
                const actor = {
                    id: lane.id,
                    name: this.formatActorName(lane.name)
                };
                this.useCaseModel.actors.push(actor);
                this.participantMap.set(lane.id, actor);
            });
        }
    }

    createUseCases() {
        this.bpmnProcess.activities.forEach(activity => {
            const useCase = {
                id: activity.id,
                name: this.formatUseCaseName(activity.name),
                actors: [],
                trigger: null,
                preConditions: [],
                scenario: [],
                postCondition: null
            };

            if (activity.participantRef && this.participantMap.has(activity.participantRef)) {
                useCase.actors.push(this.participantMap.get(activity.participantRef));
            }

            this.useCaseModel.useCases.push(useCase);
        });
    }

    generateDescriptions() {
        this.useCaseModel.useCases.forEach(useCase => {
            const activity = this.findActivityById(useCase.id);
            if (!activity) return;

            this.processTriggers(useCase, activity);
            this.processPreConditions(useCase, activity);
            this.processMessageFlows(useCase, activity);
            this.processDataAssociations(useCase, activity);
            this.inferActorsFromMessages(useCase, activity);
        });
    }

    processTriggers(useCase, activity) {
        for (const flowId of activity.incomingFlows) {
            const flow = this.findSequenceFlowById(flowId);
            if (!flow) continue;

            const sourceEvent = this.bpmnProcess.events.find(
                e => e.id === flow.sourceRef && e.eventType === 'start'
            );

            if (sourceEvent) {
                if (sourceEvent.eventType === 'timer') {
                    useCase.trigger = `The time-date ${sourceEvent.name} is reached.`;
                } else if (sourceEvent.eventType === 'message') {
                    useCase.trigger = `Message '${sourceEvent.name}' is received.`;
                } else if (sourceEvent.name) {
                    useCase.trigger = sourceEvent.name;
                } else {
                    useCase.trigger = 'Process starts.';
                }
                break;
            }
        }
    }

    processPreConditions(useCase, activity) {
        for (const flowId of activity.incomingFlows) {
            const flow = this.findSequenceFlowById(flowId);
            if (!flow) continue;

            const sourceGateway = this.bpmnProcess.gateways.find(g => g.id === flow.sourceRef);

            if (sourceGateway) {
                let condition;
                if (flow.name) {
                    condition = `The ${sourceGateway.name || 'decision'} is ${flow.name}.`;
                } else if (flow.conditionExpression) {
                    condition = flow.conditionExpression;
                } else if (sourceGateway.name) {
                    condition = `The ${sourceGateway.name} condition is met.`;
                } else {
                    continue;
                }
                useCase.preConditions.push(condition);
            }

            const sourceActivity = this.findActivityById(flow.sourceRef);
            if (sourceActivity && sourceActivity.id !== activity.id) {
                const condition = `${sourceActivity.name} has been completed.`;
                useCase.preConditions.push(condition);
            }
        }
    }

    processMessageFlows(useCase, activity) {
        activity.incomingMessages.forEach(msgFlowId => {
            const msgFlow = this.findMessageFlowById(msgFlowId);
            if (!msgFlow) return;

            const sourceParticipant = this.findParticipantForElement(msgFlow.sourceRef);
            if (sourceParticipant) {
                const actor = this.participantMap.get(sourceParticipant.id);
                if (actor && !useCase.actors.find(a => a.id === actor.id)) {
                    useCase.actors.push(actor);
                }
                const step = `Receives ${msgFlow.name || 'information'} from ${sourceParticipant.name}.`;
                useCase.scenario.push(step);
            }
        });

        activity.outgoingMessages.forEach(msgFlowId => {
            const msgFlow = this.findMessageFlowById(msgFlowId);
            if (!msgFlow) return;

            const targetParticipant = this.findParticipantForElement(msgFlow.targetRef);
            if (targetParticipant) {
                const actor = this.participantMap.get(targetParticipant.id);
                if (actor && !useCase.actors.find(a => a.id === actor.id)) {
                    useCase.actors.push(actor);
                }
                const step = `Sends ${msgFlow.name || 'information'} to ${targetParticipant.name}.`;
                useCase.scenario.push(step);
            }
        });
    }

    processDataAssociations(useCase, activity) {
        activity.incomingData.forEach(dataAssocId => {
            const dataAssoc = this.findDataAssociationById(dataAssocId);
            if (!dataAssoc) return;

            const dataObj = this.findDataObjectById(dataAssoc.sourceRef);
            if (dataObj) {
                const step = `Reads information from ${dataObj.name}.`;
                useCase.scenario.push(step);
            }
        });

        activity.outgoingData.forEach(dataAssocId => {
            const dataAssoc = this.findDataAssociationById(dataAssocId);
            if (!dataAssoc) return;

            const dataObj = this.findDataObjectById(dataAssoc.targetRef);
            if (dataObj) {
                const step = `Sends ${dataObj.name}.`;
                useCase.scenario.push(step);
            }
        });
    }

    inferActorsFromMessages(useCase, activity) {
        if (useCase.actors.length === 0) {
            const allMessages = [...activity.incomingMessages, ...activity.outgoingMessages];
            allMessages.forEach(msgFlowId => {
                const msgFlow = this.findMessageFlowById(msgFlowId);
                if (!msgFlow) return;

                [msgFlow.sourceRef, msgFlow.targetRef].forEach(elementId => {
                    const participant = this.findParticipantForElement(elementId);
                    if (participant && this.participantMap.has(participant.id)) {
                        const actor = this.participantMap.get(participant.id);
                        if (!useCase.actors.find(a => a.id === actor.id)) {
                            useCase.actors.push(actor);
                        }
                    }
                });
            });
        }
    }

    findActivityById(id) {
        return this.bpmnProcess.activities.find(a => a.id === id);
    }

    findSequenceFlowById(id) {
        return this.bpmnProcess.sequenceFlows.find(f => f.id === id);
    }

    findMessageFlowById(id) {
        return this.bpmnProcess.messageFlows.find(f => f.id === id);
    }

    findDataAssociationById(id) {
        return this.bpmnProcess.dataAssociations.find(da => da.id === id);
    }

    findDataObjectById(id) {
        return this.bpmnProcess.dataObjects.find(d => d.id === id);
    }

    findParticipantForElement(elementId) {
        const participant = this.bpmnProcess.participants.find(p => p.id === elementId);
        if (participant) return participant;

        const activity = this.findActivityById(elementId);
        if (activity && activity.participantRef) {
            return this.bpmnProcess.participants.find(p => p.id === activity.participantRef) ||
                   this.bpmnProcess.lanes.find(l => l.id === activity.participantRef);
        }

        return null;
    }

    formatUseCaseName(name) {
        return name.trim();
    }

    formatActorName(name) {
        return name.trim();
    }

    generatePlantUML() {
        let puml = '@startuml\n';
        puml += 'left to right direction\n\n';

        this.useCaseModel.actors.forEach(actor => {
            puml += `actor "${actor.name}" as ${this.sanitizeId(actor.id)}\n`;
        });

        puml += '\n';

        this.useCaseModel.useCases.forEach(useCase => {
            const ucId = this.sanitizeId(useCase.id);
            puml += `usecase "${useCase.name}" as ${ucId}\n`;

            useCase.actors.forEach(actor => {
                puml += `${this.sanitizeId(actor.id)} --> ${ucId}\n`;
            });
        });

        puml += '\n@enduml';
        return puml;
    }

    sanitizeId(id) {
        return id.replace(/[^a-zA-Z0-9_]/g, '_');
    }

    exportAsText() {
        let text = `Use Case Model: ${this.useCaseModel.name}\n`;
        text += '='.repeat(50) + '\n\n';

        text += 'Actors:\n';
        text += '-'.repeat(50) + '\n';
        this.useCaseModel.actors.forEach(actor => {
            text += `- ${actor.name}\n`;
        });

        text += '\n\nUse Cases:\n';
        text += '='.repeat(50) + '\n\n';

        this.useCaseModel.useCases.forEach(useCase => {
            text += `Use Case: ${useCase.name}\n`;
            text += '-'.repeat(50) + '\n';

            if (useCase.actors.length > 0) {
                text += `Actors: ${useCase.actors.map(a => a.name).join(', ')}\n`;
            }

            if (useCase.trigger) {
                text += `Trigger: ${useCase.trigger}\n`;
            }

            if (useCase.preConditions.length > 0) {
                text += 'Pre-conditions:\n';
                useCase.preConditions.forEach(pc => text += `  - ${pc}\n`);
            }

            if (useCase.scenario.length > 0) {
                text += 'Scenario:\n';
                useCase.scenario.forEach((step, idx) => text += `  ${idx + 1}. ${step}\n`);
            }

            if (useCase.postCondition) {
                text += `Post-condition: ${useCase.postCondition}\n`;
            }

            text += '\n';
        });

        return text;
    }

    exportAsMarkdown() {
        let md = `# Use Case Model: ${this.useCaseModel.name}\n\n`;

        md += '## Actors\n\n';
        this.useCaseModel.actors.forEach(actor => {
            md += `- **${actor.name}**\n`;
        });

        md += '\n## Use Cases\n\n';

        this.useCaseModel.useCases.forEach(useCase => {
            md += `### ${useCase.name}\n\n`;

            if (useCase.actors.length > 0) {
                md += `**Actors:** ${useCase.actors.map(a => a.name).join(', ')}\n\n`;
            }

            if (useCase.trigger) {
                md += `**Trigger:** ${useCase.trigger}\n\n`;
            }

            if (useCase.preConditions.length > 0) {
                md += '**Pre-conditions:**\n\n';
                useCase.preConditions.forEach(pc => md += `- ${pc}\n`);
                md += '\n';
            }

            if (useCase.scenario.length > 0) {
                md += '**Scenario:**\n\n';
                useCase.scenario.forEach((step, idx) => md += `${idx + 1}. ${step}\n`);
                md += '\n';
            }

            if (useCase.postCondition) {
                md += `**Post-condition:** ${useCase.postCondition}\n\n`;
            }
        });

        return md;
    }

    exportAsJSON() {
        return JSON.stringify(this.useCaseModel, null, 2);
    }
}
