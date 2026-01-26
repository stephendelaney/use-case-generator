/**
 * Main Application - Handles UI interactions and orchestration
 */

let currentBPMNProcess = null;
let currentUseCaseModel = null;
let currentGenerator = null;
let currentFile = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    setupFileHandling();
});

function setupFileHandling() {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');

    uploadArea.addEventListener('click', () => {
        fileInput.click();
    });

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFile(e.target.files[0]);
        }
    });
}

function handleFile(file) {
    if (!file.name.endsWith('.bpmn') && !file.name.endsWith('.xml')) {
        alert('Please upload a BPMN (.bpmn or .xml) file');
        return;
    }

    currentFile = file;

    const fileName = document.getElementById('fileName');
    const fileSize = document.getElementById('fileSize');
    const fileInfo = document.getElementById('fileInfo');
    const uploadArea = document.getElementById('uploadArea');
    const generateBtn = document.getElementById('generateBtn');

    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);

    uploadArea.style.display = 'none';
    fileInfo.style.display = 'flex';
    generateBtn.style.display = 'block';
}

function clearFile() {
    currentFile = null;
    currentBPMNProcess = null;
    currentUseCaseModel = null;
    currentGenerator = null;

    document.getElementById('fileInput').value = '';
    document.getElementById('uploadArea').style.display = 'flex';
    document.getElementById('fileInfo').style.display = 'none';
    document.getElementById('generateBtn').style.display = 'none';
    document.getElementById('resultsSection').style.display = 'none';
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

async function generateUseCases() {
    if (!currentFile) return;

    const generateBtn = document.getElementById('generateBtn');
    const originalText = generateBtn.textContent;
    generateBtn.disabled = true;
    generateBtn.innerHTML = '<span class="loading"></span> Generating...';

    try {
        const fileContent = await readFileAsText(currentFile);

        const parser = new BPMNParser();
        currentBPMNProcess = parser.parseFile(fileContent);

        currentGenerator = new UseCaseGenerator();
        currentUseCaseModel = currentGenerator.generate(currentBPMNProcess);

        displayResults();

        document.getElementById('resultsSection').style.display = 'block';
        document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });

    } catch (error) {
        console.error('Error generating use cases:', error);
        alert('Error parsing BPMN file: ' + error.message);
    } finally {
        generateBtn.disabled = false;
        generateBtn.textContent = originalText;
    }
}

function readFileAsText(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = (e) => reject(e);
        reader.readAsText(file);
    });
}

function displayResults() {
    displayUseCases();
    displayPlantUML();
    displayBPMNStructure();
}

function displayUseCases() {
    const container = document.getElementById('useCasesContent');
    container.innerHTML = '';

    if (currentUseCaseModel.useCases.length === 0) {
        container.innerHTML = '<p>No use cases were generated. The BPMN file may not contain any activities.</p>';
        return;
    }

    currentUseCaseModel.useCases.forEach(useCase => {
        const card = document.createElement('div');
        card.className = 'use-case-card';

        let html = `<h4>${escapeHtml(useCase.name)}</h4>`;

        if (useCase.actors.length > 0) {
            html += '<div class="use-case-field">';
            html += '<strong>Actors:</strong>';
            html += '<div class="actors-list">';
            useCase.actors.forEach(actor => {
                html += `<span class="actor-badge">${escapeHtml(actor.name)}</span>`;
            });
            html += '</div></div>';
        }

        if (useCase.trigger) {
            html += '<div class="use-case-field">';
            html += '<strong>Trigger:</strong>';
            html += `<p>${escapeHtml(useCase.trigger)}</p>`;
            html += '</div>';
        }

        if (useCase.preConditions.length > 0) {
            html += '<div class="use-case-field">';
            html += '<strong>Pre-conditions:</strong>';
            html += '<ul>';
            useCase.preConditions.forEach(pc => {
                html += `<li>${escapeHtml(pc)}</li>`;
            });
            html += '</ul></div>';
        }

        if (useCase.scenario.length > 0) {
            html += '<div class="use-case-field">';
            html += '<strong>Scenario:</strong>';
            html += '<ul>';
            useCase.scenario.forEach(step => {
                html += `<li>${escapeHtml(step)}</li>`;
            });
            html += '</ul></div>';
        }

        if (useCase.postCondition) {
            html += '<div class="use-case-field">';
            html += '<strong>Post-condition:</strong>';
            html += `<p>${escapeHtml(useCase.postCondition)}</p>`;
            html += '</div>';
        }

        card.innerHTML = html;
        container.appendChild(card);
    });
}

function displayPlantUML() {
    const container = document.getElementById('diagramContent');
    const plantUML = currentGenerator.generatePlantUML();
    container.textContent = plantUML;
}

function displayBPMNStructure() {
    const container = document.getElementById('bpmnContent');
    container.innerHTML = '';

    let html = '';

    if (currentBPMNProcess.participants.length > 0) {
        html += '<div class="bpmn-section">';
        html += '<h4>Participants</h4>';
        html += '<ul class="bpmn-list">';
        currentBPMNProcess.participants.forEach(p => {
            html += `<li><strong>${escapeHtml(p.name)}</strong> (${p.id})</li>`;
        });
        html += '</ul></div>';
    }

    if (currentBPMNProcess.activities.length > 0) {
        html += '<div class="bpmn-section">';
        html += '<h4>Activities</h4>';
        html += '<ul class="bpmn-list">';
        currentBPMNProcess.activities.forEach(a => {
            html += `<li><strong>${escapeHtml(a.name)}</strong> - ${a.activityType}</li>`;
        });
        html += '</ul></div>';
    }

    if (currentBPMNProcess.events.length > 0) {
        html += '<div class="bpmn-section">';
        html += '<h4>Events</h4>';
        html += '<ul class="bpmn-list">';
        currentBPMNProcess.events.forEach(e => {
            html += `<li><strong>${escapeHtml(e.name || 'Unnamed Event')}</strong> - ${e.eventType}</li>`;
        });
        html += '</ul></div>';
    }

    if (currentBPMNProcess.gateways.length > 0) {
        html += '<div class="bpmn-section">';
        html += '<h4>Gateways</h4>';
        html += '<ul class="bpmn-list">';
        currentBPMNProcess.gateways.forEach(g => {
            html += `<li><strong>${escapeHtml(g.name || 'Unnamed Gateway')}</strong> - ${g.gatewayType}</li>`;
        });
        html += '</ul></div>';
    }

    container.innerHTML = html;
}

function showTab(tabName) {
    document.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-panel').forEach(panel => {
        panel.classList.remove('active');
    });

    event.target.classList.add('active');

    const tabPanels = {
        'useCases': 'useCasesTab',
        'diagram': 'diagramTab',
        'bpmn': 'bpmnTab'
    };

    document.getElementById(tabPanels[tabName]).classList.add('active');
}

function exportAs(format) {
    if (!currentGenerator || !currentUseCaseModel) return;

    let content, filename, mimeType;

    switch (format) {
        case 'text':
            content = currentGenerator.exportAsText();
            filename = 'use-cases.txt';
            mimeType = 'text/plain';
            break;
        case 'markdown':
            content = currentGenerator.exportAsMarkdown();
            filename = 'use-cases.md';
            mimeType = 'text/markdown';
            break;
        case 'json':
            content = currentGenerator.exportAsJSON();
            filename = 'use-cases.json';
            mimeType = 'application/json';
            break;
        case 'plantuml':
            content = currentGenerator.generatePlantUML();
            filename = 'use-case-diagram.puml';
            mimeType = 'text/plain';
            break;
        default:
            return;
    }

    downloadFile(content, filename, mimeType);
}

function downloadFile(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

function copyToClipboard() {
    const content = document.getElementById('diagramContent').textContent;
    navigator.clipboard.writeText(content).then(() => {
        const btn = event.target;
        const originalText = btn.textContent;
        btn.textContent = 'Copied!';
        setTimeout(() => {
            btn.textContent = originalText;
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy:', err);
        alert('Failed to copy to clipboard');
    });
}

function renderPlantUML() {
    const plantUML = currentGenerator.generatePlantUML();
    const renderDiv = document.getElementById('diagramRender');
    const img = document.getElementById('diagramImage');

    const encoded = encodePlantUML(plantUML);
    const url = `https://www.plantuml.com/plantuml/svg/${encoded}`;

    img.src = url;
    renderDiv.style.display = 'block';

    img.onload = () => {
        renderDiv.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    };

    img.onerror = () => {
        alert('Failed to render diagram. Please check your PlantUML syntax.');
        renderDiv.style.display = 'none';
    };
}

function encodePlantUML(text) {
    const utf8 = unescape(encodeURIComponent(text));
    const compressed = deflate(utf8, 9);
    return encode64(compressed);
}

function encode64(data) {
    let r = '';
    const encode = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';

    for (let i = 0; i < data.length; i += 3) {
        if (i + 2 === data.length) {
            r += append3bytes(data.charCodeAt(i), data.charCodeAt(i + 1), 0);
        } else if (i + 1 === data.length) {
            r += append3bytes(data.charCodeAt(i), 0, 0);
        } else {
            r += append3bytes(data.charCodeAt(i), data.charCodeAt(i + 1), data.charCodeAt(i + 2));
        }
    }
    return r;

    function append3bytes(b1, b2, b3) {
        const c1 = b1 >> 2;
        const c2 = ((b1 & 0x3) << 4) | (b2 >> 4);
        const c3 = ((b2 & 0xF) << 2) | (b3 >> 6);
        const c4 = b3 & 0x3F;
        let r = '';
        r += encode.charAt(c1 & 0x3F);
        r += encode.charAt(c2 & 0x3F);
        r += encode.charAt(c3 & 0x3F);
        r += encode.charAt(c4 & 0x3F);
        return r;
    }
}

function deflate(str, level) {
    return str;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
