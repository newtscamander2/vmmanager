const timeRangeSelect = document.getElementById('timeRangeSelect');

function timeRangeToSeconds(range) {
  switch(range) {
    case '1m': return 60;
    case '5m': return 300;
    case '30m': return 1800;
    case '1h': return 3600;
    case '12h': return 43200;
    case '24h': return 86400;
    case '30d': return 2592000;
    case '90d': return 7776000;
    default: return 300;
  }
}

async function fetchPrometheusData(apiUrl, rangeSeconds) {
  const url = `${apiUrl}?range=${rangeSeconds}&device_id=${deviceId}`;
  try {
    const response = await fetch(url);
    if (!response.ok) throw new Error(`Failed fetching ${url}`);
    const data = await response.json();
    if (!data.results || data.results.length === 0) throw new Error('No data');
    return data.results[0].values;
  } catch (error) {
    console.error(error);
    return [];
  }
}

function processValues(values) {
  const labels = values.map(v => new Date(v[0] * 1000).toLocaleTimeString());
  const dataPoints = values.map(v => parseFloat(v[1]));
  return { labels, dataPoints };
}

let cpuChart, ramChart, diskIoChart;

async function renderCpuChart(rangeSeconds) {
  const values = await fetchPrometheusData('/api/cpu-usage/', rangeSeconds);
  const { labels, dataPoints } = processValues(values);
  const cpuData = dataPoints.map(v => (1 - v) * 100); // invert idle to usage

  if (cpuChart) cpuChart.destroy();

  const ctx = document.getElementById('cpuChart').getContext('2d');
  cpuChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'CPU Usage (%)',
        data: cpuData,
        borderColor: 'rgba(75, 192, 192, 1)',
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        fill: true,
        tension: 0.2
      }]
    },
    options: {
      scales: {
        y: { beginAtZero: true, max: 100 }
      },
      plugins: {
        legend: { labels: { font: { size: 12 } } }
      }
    }
  });
}

async function renderRamChart(rangeSeconds) {
  const values = await fetchPrometheusData('/api/ram-usage/', rangeSeconds);
  const { labels, dataPoints } = processValues(values);
  const ramData = dataPoints.map(v => parseFloat(v));

  if (ramChart) ramChart.destroy();

  const ctx = document.getElementById('ramChart').getContext('2d');
  ramChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'RAM Usage (GB)',
        data: ramData,
        borderColor: 'rgba(153, 102, 255, 1)',
        backgroundColor: 'rgba(153, 102, 255, 0.2)',
        fill: true,
        tension: 0.2
      }]
    },
    options: {
      scales: {
        y: { beginAtZero: true }
      },
      plugins: {
        legend: { labels: { font: { size: 12 } } }
      }
    }
  });
}

async function renderDiskIoChart(rangeSeconds) {
  const readValues = await fetchPrometheusData('/api/disk-read-usage/', rangeSeconds);
  const writeValues = await fetchPrometheusData('/api/disk-write-usage/', rangeSeconds);

  const { labels: readLabels, dataPoints: readData } = processValues(readValues);
  const { dataPoints: writeData } = processValues(writeValues);

  if (diskIoChart) diskIoChart.destroy();

  const ctx = document.getElementById('diskIoChart').getContext('2d');
  diskIoChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: readLabels,
      datasets: [
        {
          label: 'Disk Read (MB/s)',
          data: readData,
          borderColor: 'rgba(54, 162, 235, 1)',
          backgroundColor: 'rgba(54, 162, 235, 0.2)',
          fill: true,
          tension: 0.2
        },
        {
          label: 'Disk Write (MB/s)',
          data: writeData,
          borderColor: 'rgba(255, 99, 132, 1)',
          backgroundColor: 'rgba(255, 99, 132, 0.2)',
          fill: true,
          tension: 0.2
        }
      ]
    },
    options: {
      scales: {
        y: {
          beginAtZero: true,
          title: { display: true, text: 'MB/s' }
        }
      },
      plugins: {
        legend: {
          display: true,
          labels: { font: { size: 12 } }
        }
      }
    }
  });
}

async function updateCharts() {
  const selectedRange = timeRangeSelect.value;
  const seconds = timeRangeToSeconds(selectedRange);
  await Promise.all([
    renderCpuChart(seconds),
    renderRamChart(seconds),
    renderDiskIoChart(seconds)
  ]);
}

// Initial load
updateCharts();

// Update on dropdown change
timeRangeSelect.addEventListener('change', updateCharts);
