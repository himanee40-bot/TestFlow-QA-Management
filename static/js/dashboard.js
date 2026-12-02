// TestFlow Chart.js Helper Script
document.addEventListener("DOMContentLoaded", function () {
    // 1. Pass vs Fail Chart
    const passFailCtx = document.getElementById('passFailChart');
    if (passFailCtx) {
        const rawData = JSON.parse(passFailCtx.getAttribute('data-chart-values') || '[0,0,0,0]');
        new Chart(passFailCtx, {
            type: 'doughnut',
            data: {
                labels: ['Passed', 'Failed', 'Blocked', 'Not Executed'],
                datasets: [{
                    data: rawData,
                    backgroundColor: ['#10b981', '#ef4444', '#f97316', '#64748b'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // 2. Manual vs Automated Chart
    const execTypeCtx = document.getElementById('executionTypeChart');
    if (execTypeCtx) {
        const rawData = JSON.parse(execTypeCtx.getAttribute('data-chart-values') || '[0,0]');
        new Chart(execTypeCtx, {
            type: 'doughnut',
            data: {
                labels: ['Manual', 'Automated'],
                datasets: [{
                    data: rawData,
                    backgroundColor: ['#64748b', '#2563eb'],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // 3. Bug Severity Chart
    const bugSevCtx = document.getElementById('bugSeverityChart');
    if (bugSevCtx) {
        const rawData = JSON.parse(bugSevCtx.getAttribute('data-chart-values') || '[0,0,0,0]');
        new Chart(bugSevCtx, {
            type: 'bar',
            data: {
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{
                    label: 'Defects Count',
                    data: rawData,
                    backgroundColor: ['#991b1b', '#dc2626', '#d97706', '#0284c7'],
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true, ticks: { stepSize: 1 } }
                },
                plugins: {
                    legend: { display: false }
                }
            }
        });
    }

    // 4. Execution Trend Line Chart
    const trendCtx = document.getElementById('executionTrendChart');
    if (trendCtx) {
        const dates = JSON.parse(trendCtx.getAttribute('data-dates') || '[]');
        const counts = JSON.parse(trendCtx.getAttribute('data-counts') || '[]');
        new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: dates,
                datasets: [{
                    label: 'Executions Count',
                    data: counts,
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    fill: true,
                    tension: 0.3,
                    pointRadius: 4,
                    pointBackgroundColor: '#2563eb'
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: { beginAtZero: true, ticks: { stepSize: 1 } }
                }
            }
        });
    }
});
