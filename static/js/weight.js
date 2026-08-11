/**
 * 体重模块 JS
 */

let weightChart = null;

async function loadWeightPage() {
  const dateInput = document.getElementById('weightDate');
  if (dateInput && !dateInput.value) dateInput.value = todayStr();

  await Promise.all([loadWeightChart(30), loadWeightList()]);
}

async function loadWeightChart(days) {
  const stats = await API.get(`/api/weight/stats?days=${days}`);
  const trend = stats.trend || [];

  const labels = trend.map(t => formatDate(t.date));
  const data = trend.map(t => t.weight);

  const canvas = document.getElementById('weightChart');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  if (weightChart) weightChart.destroy();

  const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const gridColor = isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.06)';
  const textColor = isDark ? '#aaa' : '#757575';

  weightChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: '体重 (kg)',
        data,
        borderColor: '#4CAF50',
        backgroundColor: 'rgba(76,175,80,0.1)',
        fill: true,
        tension: 0.4,
        pointRadius: 4,
        pointBackgroundColor: '#4CAF50',
        borderWidth: 2
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: {
          grid: { color: gridColor },
          ticks: { color: textColor, font: { size: 11 } }
        },
        y: {
          grid: { color: gridColor },
          ticks: { color: textColor, font: { size: 11 } },
          // 不从零开始，让小波动更明显
          min: data.length ? Math.floor(Math.min(...data) - 2) : undefined
        }
      }
    }
  });
}

async function loadWeightList() {
  const records = await API.get('/api/weight?limit=30');
  const container = document.getElementById('weightList');
  if (!container) return;

  if (!records.length) {
    container.innerHTML = '<div class="empty-state"><div class="empty-icon">📭</div><div class="empty-text">暂无体重记录</div></div>';
    return;
  }

  container.innerHTML = records.map(r => `
    <div class="list-item">
      <div class="item-info">
        <div class="item-title">${formatDate(r.date)}</div>
        <div class="item-sub">${r.note || ''}</div>
      </div>
      <div class="item-value">${r.weight} kg</div>
      <button class="btn btn-sm btn-danger" style="margin-left:8px" onclick="deleteWeight(${r.id})">删除</button>
    </div>
  `).join('');
}

async function saveWeight() {
  const date = document.getElementById('weightDate').value;
  const weight = parseFloat(document.getElementById('weightValue').value);
  const note = document.getElementById('weightNote').value;

  if (!date || !weight) {
    alert('请填写日期和体重');
    return;
  }

  await API.post('/api/weight', { date, weight, note });
  closeModal('weightModal');
  await loadWeightPage();
  await loadDashboard();
}

async function deleteWeight(id) {
  if (!confirm('确定删除该记录吗？')) return;
  await API.del(`/api/weight/${id}`);
  await loadWeightPage();
  await loadDashboard();
}

function showWeightModal() {
  document.getElementById('weightDate').value = todayStr();
  document.getElementById('weightValue').value = '';
  document.getElementById('weightNote').value = '';
  showModal('weightModal');
}

// 图表时间范围切换
document.addEventListener('click', function(e) {
  if (e.target.classList.contains('chart-range')) {
    document.querySelectorAll('.chart-range').forEach(b => b.classList.remove('active'));
    e.target.classList.add('active');
    loadWeightChart(parseInt(e.target.dataset.days));
  }
});
