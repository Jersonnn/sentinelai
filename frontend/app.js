// State
let currentAnalysis = null;

// DOM Elements (will be initialized after DOM loads)
let entityInput, analyzeBtn, loadingState, resultsSection, errorState, exportBtn, retryBtn;

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    // Get DOM elements
    entityInput = document.getElementById('entityInput');
    analyzeBtn = document.getElementById('analyzeBtn');
    loadingState = document.getElementById('loadingState');
    resultsSection = document.getElementById('resultsSection');
    errorState = document.getElementById('errorState');
    exportBtn = document.getElementById('exportBtn');
    retryBtn = document.getElementById('retryBtn');

    // Event Listeners
    analyzeBtn.addEventListener('click', handleAnalyze);
    entityInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleAnalyze();
    });

    document.querySelectorAll('.example-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            entityInput.value = chip.dataset.entity;
            handleAnalyze();
        });
    });

    exportBtn.addEventListener('click', exportReport);
    retryBtn.addEventListener('click', handleAnalyze);
});

// Main Analysis Function
async function handleAnalyze() {
    const entity = entityInput.value.trim();
    
    if (!entity) {
        entityInput.focus();
        return;
    }
    
    // Show loading
    hideAll();
    loadingState.classList.remove('hidden');
    analyzeBtn.classList.add('loading');
    
    try {
        const response = await fetch('/api/v1/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ entity_name: entity })
        });
        
        if (!response.ok) {
            throw new Error(`Analysis failed: ${response.statusText}`);
        }
        
        currentAnalysis = await response.json();
        displayResults(currentAnalysis);
        
    } catch (error) {
        showError(error.message);
    } finally {
        analyzeBtn.classList.remove('loading');
    }
}

// Display Results
function displayResults(data) {
    hideAll();
    resultsSection.classList.remove('hidden');
    
    // Validate data structure
    if (!data || typeof data !== 'object') {
        showError('Invalid response from server');
        return;
    }
    
    // Entity Name (API returns company_name)
    document.getElementById('entityName').textContent = data.company_name || 'Unknown';
    
    // Risk Score
    const riskScore = (data.risk_score || 0).toFixed(1);
    document.getElementById('riskScore').textContent = riskScore;
    
    // Animate risk circle
    const circle = document.getElementById('riskCircle');
    const percentage = ((data.risk_score || 0) / 10) * 100;
    const circumference = 339.292;
    const offset = circumference - (percentage / 100) * circumference;
    circle.style.strokeDashoffset = offset;
    
    // Color based on risk
    if ((data.risk_score || 0) < 3.5) {
        circle.style.stroke = '#10b981';
    } else if ((data.risk_score || 0) < 6.5) {
        circle.style.stroke = '#f59e0b';
    } else {
        circle.style.stroke = '#ef4444';
    }
    
    // Risk Level Badge
    const badge = document.getElementById('riskLevelBadge');
    const level = document.getElementById('riskLevel');
    level.textContent = data.risk_level || 'UNKNOWN';
    badge.className = 'risk-badge ' + (data.risk_level || 'unknown').toLowerCase();
    
    // Summary
    document.getElementById('riskSummary').textContent = data.summary || 'No summary available';
    
    // Confidence
    const confidence = Math.round((data.confidence_score || 0) * 100);
    document.getElementById('confidenceValue').textContent = confidence + '%';
    document.getElementById('confidenceBar').style.width = confidence + '%';
    
    // Risk Breakdown
    displayRiskBreakdown(data.risk_breakdown || {});
    
    // Signals (API has positive_signals and we need to extract negative from risk_breakdown)
    displaySignals(data);
    
    // Contradictions
    displayContradictions(data.contradictions_detected || []);
    
    // Recommendation
    document.getElementById('recommendation').textContent = data.recommendation || 'No recommendation available';
    
    // Sources (API has citations)
    displaySources(data.citations || []);
}

function displayRiskBreakdown(breakdown) {
    const container = document.getElementById('riskBreakdown');
    container.innerHTML = '';
    
    const categories = [
        { key: 'legal_risk', label: 'Legal' },
        { key: 'financial_risk', label: 'Financial' },
        { key: 'reputation_risk', label: 'Reputation' },
        { key: 'governance_risk', label: 'Governance' },
        { key: 'operational_risk', label: 'Operational' }
    ];
    
    categories.forEach(cat => {
        // Calculate average severity from RiskSignal array
        const risks = breakdown[cat.key] || [];
        let score = 0.0;
        
        if (Array.isArray(risks) && risks.length > 0) {
            const totalSeverity = risks.reduce((sum, risk) => sum + (risk.severity || 0), 0);
            score = totalSeverity / risks.length;
        }
        
        const item = document.createElement('div');
        item.className = 'breakdown-item';
        item.innerHTML = `
            <span class="breakdown-label">${cat.label}</span>
            <span class="breakdown-value">${score.toFixed(1)}</span>
        `;
        container.appendChild(item);
    });
}

function displaySignals(data) {
    const positiveContainer = document.getElementById('positiveSignals');
    const negativeContainer = document.getElementById('negativeSignals');
    
    positiveContainer.innerHTML = '';
    negativeContainer.innerHTML = '';
    
    // Get positive signals from API
    const positive = (data.positive_signals || []).slice(0, 5);
    
    // Get negative signals from risk_breakdown
    const negative = [];
    if (data.risk_breakdown) {
        const breakdown = data.risk_breakdown;
        ['legal_risk', 'financial_risk', 'governance_risk', 'reputation_risk', 'operational_risk'].forEach(key => {
            if (Array.isArray(breakdown[key])) {
                negative.push(...breakdown[key]);
            }
        });
    }
    const topNegative = negative.slice(0, 5);
    
    if (positive.length === 0) {
        positiveContainer.innerHTML = '<p style="color: var(--text-tertiary); font-size: 14px;">No positive signals found</p>';
    } else {
        positive.forEach(item => {
            const el = createSignalElement(item, 'positive');
            positiveContainer.appendChild(el);
        });
    }
    
    if (topNegative.length === 0) {
        negativeContainer.innerHTML = '<p style="color: var(--text-tertiary); font-size: 14px;">No risk indicators found</p>';
    } else {
        topNegative.forEach(item => {
            const el = createSignalElement(item, 'negative');
            negativeContainer.appendChild(el);
        });
    }
}

function createSignalElement(item, type) {
    const el = document.createElement('div');
    el.className = `signal-item ${type}`;
    
    const meta = [];
    if (item.category) meta.push(capitalize(item.category));
    if (item.severity) meta.push(`Severity: ${item.severity}/10`);
    if (item.date) meta.push(item.date);
    
    el.innerHTML = `
        <div>${item.description}</div>
        ${meta.length > 0 ? `<div class="signal-meta">${meta.join(' • ')}</div>` : ''}
    `;
    
    return el;
}

function displayContradictions(contradictions) {
    const card = document.getElementById('contradictionsCard');
    const container = document.getElementById('contradictionsList');
    
    // Ensure contradictions is an array
    if (!Array.isArray(contradictions) || contradictions.length === 0) {
        card.classList.add('hidden');
        return;
    }
    
    card.classList.remove('hidden');
    container.innerHTML = '';
    
    contradictions.forEach(item => {
        const el = document.createElement('div');
        el.className = 'contradiction-item';
        el.innerHTML = `
            <div class="contradiction-claims">
                <div class="claim">${item.claim_a} <small>(${item.source_a})</small></div>
                <div class="claim">${item.claim_b} <small>(${item.source_b})</small></div>
            </div>
            <div class="contradiction-explanation">${item.explanation}</div>
        `;
        container.appendChild(el);
    });
}

function displaySources(citations) {
    const container = document.getElementById('sourcesList');
    container.innerHTML = '';
    
    // Ensure citations is an array
    if (!Array.isArray(citations)) {
        citations = [];
    }
    
    if (citations.length === 0) {
        container.innerHTML = '<p style="color: var(--text-tertiary); font-size: 14px;">No sources available</p>';
        return;
    }
    
    citations.forEach(citation => {
        const el = document.createElement('a');
        el.className = 'source-item';
        el.href = citation.source_url;
        el.target = '_blank';
        el.rel = 'noopener noreferrer';
        
        const domain = extractDomain(citation.source_url);
        
        el.innerHTML = `
            <span class="source-domain">${domain}</span>
            <span style="flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${citation.source_title}</span>
        `;
        container.appendChild(el);
    });
}

// Export Report
function exportReport() {
    if (!currentAnalysis) return;
    
    const dataStr = JSON.stringify(currentAnalysis, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `sentinelai-${currentAnalysis.entity_name}-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
}

// Error Handling
function showError(message) {
    hideAll();
    errorState.classList.remove('hidden');
    document.getElementById('errorMessage').textContent = message;
}

// Utilities
function hideAll() {
    loadingState.classList.add('hidden');
    resultsSection.classList.add('hidden');
    errorState.classList.add('hidden');
}

function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

function extractDomain(url) {
    try {
        return new URL(url).hostname;
    } catch {
        return url;
    }
}
