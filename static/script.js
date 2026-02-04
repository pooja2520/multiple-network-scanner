// Global variables
let currentResults = null;
let currentActiveTab = 'single';

// DOM Elements
const tabButtons = document.querySelectorAll('.tab-btn');
const tabContents = document.querySelectorAll('.tab-content');
const scanBtn = document.getElementById('scan-btn');
const singleIpInput = document.getElementById('single-ip');
const bulkIpsInput = document.getElementById('bulk-ips');
const initialState = document.getElementById('initial-state');
const scanningState = document.getElementById('scanning-state');
const resultsState = document.getElementById('results-state');
const resultsContainer = document.getElementById('results-container');
const newScanBtn = document.getElementById('new-scan-btn');
const downloadBtn = document.getElementById('download-btn');

// Tab switching
tabButtons.forEach(button => {
    button.addEventListener('click', () => {
        const tab = button.getAttribute('data-tab');
        
        // Update tab buttons
        tabButtons.forEach(btn => btn.classList.remove('active'));
        button.classList.add('active');
        
        // Update tab content
        tabContents.forEach(content => content.classList.remove('active'));
        document.getElementById(`${tab}-tab`).classList.add('active');
        
        currentActiveTab = tab;
    });
});

// Scan button click
scanBtn.addEventListener('click', async () => {
    const ips = getIPAddresses();
    
    if (ips.length === 0) {
        alert('Please enter at least one IP address');
        return;
    }
    
    // Validate IP addresses
    const invalidIPs = ips.filter(ip => !isValidIP(ip));
    if (invalidIPs.length > 0) {
        alert(`Invalid IP address(es): ${invalidIPs.join(', ')}`);
        return;
    }
    
    await performScan(ips);
});

// New scan button click
newScanBtn.addEventListener('click', () => {
    resetUI();
});

// Download button click
downloadBtn.addEventListener('click', async () => {
    if (!currentResults) {
        alert('No scan results available');
        return;
    }
    
    await generateAndDownloadReport();
});

// Get IP addresses from inputs
function getIPAddresses() {
    if (currentActiveTab === 'single') {
        const ip = singleIpInput.value.trim();
        return ip ? [ip] : [];
    } else {
        return bulkIpsInput.value
            .split('\n')
            .map(ip => ip.trim())
            .filter(ip => ip);
    }
}

// Validate IP address
function isValidIP(ip) {
    const ipPattern = /^(\d{1,3}\.){3}\d{1,3}$/;
    if (!ipPattern.test(ip)) return false;
    
    const parts = ip.split('.');
    return parts.every(part => {
        const num = parseInt(part);
        return num >= 0 && num <= 255;
    });
}

// Perform scan
async function performScan(ips) {
    // Show scanning state
    initialState.style.display = 'none';
    resultsState.style.display = 'none';
    scanningState.style.display = 'block';
    
    // Disable scan button
    scanBtn.disabled = true;
    scanBtn.innerHTML = `
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" style="animation: spin 1s linear infinite;">
            <circle cx="12" cy="12" r="10"/>
        </svg>
        <span>Scanning...</span>
    `;
    
    try {
        const response = await fetch('/scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ ips })
        });
        
        if (!response.ok) {
            throw new Error('Scan failed');
        }
        
        const data = await response.json();
        currentResults = data.results;
        
        // Show results
        displayResults(currentResults);
        
    } catch (error) {
        console.error('Scan error:', error);
        alert('An error occurred during scanning. Check the terminal where you ran "python app.py" for detailed logs.');
        resetUI();
    } finally {
        // Re-enable scan button
        scanBtn.disabled = false;
        scanBtn.innerHTML = `
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <circle cx="11" cy="11" r="8"/>
                <path d="m21 21-4.35-4.35"/>
            </svg>
            <span>Initiate Scan</span>
        `;
    }
}

// Display scan results
function displayResults(results) {
    scanningState.style.display = 'none';
    resultsState.style.display = 'block';
    
    resultsContainer.innerHTML = '';
    
    results.forEach((result, index) => {
        const resultCard = createResultCard(result, index);
        resultsContainer.appendChild(resultCard);
    });
}

// Create result card HTML
function createResultCard(result, index) {
    const card = document.createElement('div');
    card.className = 'result-card';
    card.style.animationDelay = `${index * 0.1}s`;
    
    const vulnCount = result.vulnerabilities.length;
    
    card.innerHTML = `
        <div class="result-header">
            <div class="result-title">
                <div class="status-indicator"></div>
                <h3>${result.ip}</h3>
                <span class="status-badge">ONLINE</span>
            </div>
            <div class="result-stats">
                ${vulnCount} ${vulnCount === 1 ? 'vulnerability' : 'vulnerabilities'} found
            </div>
        </div>
        
        <!-- Reconnaissance -->
        <div class="section">
            <div class="section-header">
                <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <circle cx="11" cy="11" r="8"/>
                    <path d="m21 21-4.35-4.35"/>
                </svg>
                Reconnaissance
            </div>
            <div class="info-grid">
                <div class="info-box">
                    <div class="info-label">Hostname</div>
                    <div class="info-value">${result.hostname || 'Unknown'}</div>
                </div>
                <div class="info-box">
                    <div class="info-label">OS</div>
                    <div class="info-value">${result.os || 'Unknown'}</div>
                </div>
                <div class="info-box">
                    <div class="info-label">Status</div>
                    <div class="info-value">Active</div>
                </div>
            </div>
        </div>
        
        <!-- Open Ports -->
        <div class="section">
            <div class="section-header">
                <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <rect x="2" y="7" width="20" height="14" rx="2" ry="2"/>
                    <path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/>
                </svg>
                Open Ports & Services
            </div>
            <div class="ports-list">
                ${result.ports.map(port => createPortItem(port)).join('')}
            </div>
        </div>
        
        <!-- Vulnerabilities -->
        <div class="section">
            <div class="section-header">
                <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/>
                    <line x1="12" y1="9" x2="12" y2="13"/>
                    <line x1="12" y1="17" x2="12.01" y2="17"/>
                </svg>
                Detected Vulnerabilities
            </div>
            ${vulnCount > 0 ? 
                result.vulnerabilities.map(vuln => createVulnItem(vuln)).join('') :
                createNoVulnsMessage()
            }
        </div>
    `;
    
    return card;
}

// Create port item HTML
function createPortItem(port) {
    const riskLevel = getRiskLevel(port);
    
    return `
        <div class="port-item">
            <div class="port-info">
                <span class="port-number">${port.port}</span>
                <div class="port-details">
                    <div class="service-name">${port.service}</div>
                    <div class="service-version">${port.version}</div>
                </div>
            </div>
            <span class="risk-badge ${riskLevel}">${riskLevel.toUpperCase()}</span>
        </div>
    `;
}

// Get risk level for port
function getRiskLevel(port) {
    const highRiskPorts = [23, 21, 3306, 5432, 1433, 27017];
    const mediumRiskPorts = [80, 8080, 8000, 3000, 5000];
    
    if (highRiskPorts.includes(parseInt(port.port))) {
        return 'high';
    } else if (mediumRiskPorts.includes(parseInt(port.port))) {
        return 'medium';
    } else {
        return 'low';
    }
}

// Create vulnerability item HTML
function createVulnItem(vuln) {
    return `
        <div class="vuln-item">
            <div class="vuln-header">
                <div class="vuln-title-section">
                    <div class="vuln-id">${vuln.name || 'Unknown'}</div>
                    <h4>${vuln.description}</h4>
                </div>
                <span class="severity-badge ${vuln.severity.toLowerCase()}">${vuln.severity.toUpperCase()}</span>
            </div>
            
            ${vuln.remediation_steps ? `
                <div class="remediation-section">
                    <div class="remediation-header steps">
                        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                            <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                        </svg>
                        Remediation Steps
                    </div>
                    <ol>
                        ${vuln.remediation_steps.map(step => `<li>${step}</li>`).join('')}
                    </ol>
                    
                    <div class="remediation-header commands">
                        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <polyline points="4 17 10 11 4 5"/>
                            <line x1="12" y1="19" x2="20" y2="19"/>
                        </svg>
                        Resolution Commands
                    </div>
                    <div class="command-list">
                        ${vuln.resolution_commands.map(cmd => `<div class="command-item">${escapeHtml(cmd)}</div>`).join('')}
                    </div>
                </div>
            ` : ''}
        </div>
    `;
}

// Create no vulnerabilities message
function createNoVulnsMessage() {
    return `
        <div class="no-vulns">
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" style="width: 1.5rem; height: 1.5rem; color: #10b981;">
                <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/>
                <polyline points="22 4 12 14.01 9 11.01"/>
            </svg>
            <div>
                <h5>No Vulnerabilities Detected</h5>
                <p>This host appears to be secure based on current scan</p>
            </div>
        </div>
    `;
}

// Generate and download Excel report
async function generateAndDownloadReport() {
    downloadBtn.disabled = true;
    downloadBtn.innerHTML = `
        <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" style="animation: spin 1s linear infinite;">
            <circle cx="12" cy="12" r="10"/>
        </svg>
        <span>Generating...</span>
    `;
    
    try {
        const response = await fetch('/generate-report', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ results: currentResults })
        });
        
        if (!response.ok) {
            throw new Error('Report generation failed');
        }
        
        const data = await response.json();
        
        // Download the file
        window.location.href = `/download/${data.filename}`;
        
    } catch (error) {
        console.error('Report generation error:', error);
        alert('An error occurred while generating the report. Please try again.');
    } finally {
        downloadBtn.disabled = false;
        downloadBtn.innerHTML = `
            <svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                <polyline points="7 10 12 15 17 10"/>
                <line x1="12" y1="15" x2="12" y2="3"/>
            </svg>
            Download Excel Report
        `;
    }
}

// Reset UI to initial state
function resetUI() {
    currentResults = null;
    singleIpInput.value = '';
    bulkIpsInput.value = '';
    
    scanningState.style.display = 'none';
    resultsState.style.display = 'none';
    initialState.style.display = 'block';
    
    resultsContainer.innerHTML = '';
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('NetSec Scanner initialized');
    console.log('Terminal output will appear in the console where you ran: python app.py');
});

// Escape HTML to prevent XSS
function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

// Add spin animation to CSS dynamically
const style = document.createElement('style');
style.textContent = `
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
`;
document.head.appendChild(style);