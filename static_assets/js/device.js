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

let cpuChart, ramChart, diskIoChart, networkBytesChart, networkPacketsChart, networkErrorsChart;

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

async function renderNetworkBytesChart(rangeSeconds) {
  const rxBytes = await fetchPrometheusData('/api/network-receive-bytes/', rangeSeconds);
  const txBytes = await fetchPrometheusData('/api/network-transmit-bytes/', rangeSeconds);

  const { labels, dataPoints: rxBytesData } = processValues(rxBytes);
  const { dataPoints: txBytesData } = processValues(txBytes);

  if (networkBytesChart) networkBytesChart.destroy();

  const ctx = document.getElementById('networkBytesChart').getContext('2d');
  networkBytesChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Receive Bytes (Mb/s)',
          data: rxBytesData.map(v => (v * 8) / 1_000_000),
          borderColor: 'rgba(75, 192, 192, 1)',
          backgroundColor: 'rgba(75, 192, 192, 0.2)',
          fill: false,
          tension: 0.2
        },
        {
          label: 'Transmit Bytes (Mb/s)',
          data: txBytesData.map(v => (v * 8) / 1_000_000),
          borderColor: 'rgba(255, 159, 64, 1)',
          backgroundColor: 'rgba(255, 159, 64, 0.2)',
          fill: false,
          tension: 0.2
        }
      ]
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: true,
          title: { display: true, text: 'Megabits per second (MB)' }
        }
      },
      plugins: {
        legend: { display: true, labels: { font: { size: 12 } } },
        tooltip: { mode: 'index', intersect: false }
      }
    }
  });
}

async function renderNetworkPacketsChart(rangeSeconds) {
  const rxPackets = await fetchPrometheusData('/api/network-receive-packets/', rangeSeconds);
  const txPackets = await fetchPrometheusData('/api/network-transmit-packets/', rangeSeconds);

  const { labels, dataPoints: rxPacketsData } = processValues(rxPackets);
  const { dataPoints: txPacketsData } = processValues(txPackets);

  if (networkPacketsChart) networkPacketsChart.destroy();

  const ctx = document.getElementById('networkPacketsChart').getContext('2d');
  networkPacketsChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Receive Packets/s',
          data: rxPacketsData,
          borderColor: 'rgba(54, 162, 235, 1)',
          backgroundColor: 'rgba(54, 162, 235, 0.2)',
          fill: false,
          tension: 0.2
        },
        {
          label: 'Transmit Packets/s',
          data: txPacketsData,
          borderColor: 'rgba(153, 102, 255, 1)',
          backgroundColor: 'rgba(153, 102, 255, 0.2)',
          fill: false,
          tension: 0.2
        }
      ]
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: true,
          title: { display: true, text: 'Packets per second' }
        }
      },
      plugins: {
        legend: { display: true, labels: { font: { size: 12 } } },
        tooltip: { mode: 'index', intersect: false }
      }
    }
  });
}

async function renderNetworkErrorsChart(rangeSeconds) {
  const rxErrors = await fetchPrometheusData('/api/network-receive-errors/', rangeSeconds);
  const txErrors = await fetchPrometheusData('/api/network-transmit-errors/', rangeSeconds);

  const { labels, dataPoints: rxErrorsData } = processValues(rxErrors);
  const { dataPoints: txErrorsData } = processValues(txErrors);

  if (networkErrorsChart) networkErrorsChart.destroy();

  const ctx = document.getElementById('networkErrorsChart').getContext('2d');
  networkErrorsChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Receive Errors/s',
          data: rxErrorsData,
          borderColor: 'rgba(255, 99, 132, 1)',
          backgroundColor: 'rgba(255, 99, 132, 0.2)',
          fill: false,
          tension: 0.2
        },
        {
          label: 'Transmit Errors/s',
          data: txErrorsData,
          borderColor: 'rgba(255, 206, 86, 1)',
          backgroundColor: 'rgba(255, 206, 86, 0.2)',
          fill: false,
          tension: 0.2
        }
      ]
    },
    options: {
      responsive: true,
      scales: {
        y: {
          beginAtZero: true,
          title: { display: true, text: 'Errors per second' }
        }
      },
      plugins: {
        legend: { display: true, labels: { font: { size: 12 } } },
        tooltip: { mode: 'index', intersect: false }
      }
    }
  });
}




async function updateCharts() {
  try {
    const selectedRange = timeRangeSelect.value;
    const seconds = timeRangeToSeconds(selectedRange);
    await Promise.all([
      renderCpuChart(seconds),
      renderRamChart(seconds),
      renderDiskIoChart(seconds),
      renderNetworkBytesChart(seconds),
      renderNetworkPacketsChart(seconds),
      renderNetworkErrorsChart(seconds),

    ]);
  } catch (error) {
    console.error("Error updating charts:", error);
  }
}


// Initial load
updateCharts();

// Update on dropdown change
timeRangeSelect.addEventListener('change', updateCharts);
