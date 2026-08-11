/**
 * 仪表盘 JS
 */

let calorieRingChart = null;

async function loadDashboard() {
  const today = todayStr();
  const [dash, weekly] = await Promise.all([
    API.get(`/api/dashboard?date=${today}`),
    API.get('/api/dashboard/weekly')
  ]);

  // 数字卡片
  document.getElementById('dashCalIn').textContent = dash.total_calories_in;
  document.getElementById('dashCalOut').textContent = dash.total_calories_out;
  document.getElementById('dashNet').textContent = dash.net_calories;

  // 净热量颜色
  const netCard = document.getElementById('dashNetCard');
  netCard.classList.remove('danger');
  const netEl = document.getElementById('dashNet');
  if (dash.net_calories > 0) {
    netEl.style.color = '#F44336';
    netCard.classList.add('danger');
  } else {
    netEl.style.color = '#4CAF50';
  }

  // 体重信息
  document.getElementById('dashWeight').textContent = dash.latest_weight || '--';
  document.getElementById('dashBMI').textContent = dash.bmi || '--';
  const change = dash.weight_change_7d;
  const changeEl = document.getElementById('dashChange');
  const changeCard = document.getElementById('dashChangeCard');
  if (change !== null && change !== undefined) {
    const sign = change > 0 ? '+' : '';
    changeEl.textContent = sign + change;
    changeEl.style.color = change > 0 ? '#F44336' : (change < 0 ? '#4CAF50' : '#757575');
  } else {
    changeEl.textContent = '--';
    changeEl.style.color = '#757575';
  }

  // 本周运动
  document.getElementById('dashWorkoutDays').textContent = weekly.workout_days;
  document.getElementById('dashAvgCalOut').textContent = weekly.avg_daily_calories_out;

  // 热量环
  drawCalorieRing(dash.total_calories_in, dash.calorie_target);

  // 剩余
  const remain = dash.calorie_target - dash.total_calories_in;
  document.getElementById('ringRemain').textContent = Math.max(0, remain);
  document.getElementById('cdIn').textContent = dash.total_calories_in;
  document.getElementById('cdOut').textContent = dash.total_calories_out;
  document.getElementById('cdTarget').textContent = dash.calorie_target;
}

function drawCalorieRing(intake, target) {
  const canvas = document.getElementById('calorieRing');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  if (calorieRingChart) calorieRingChart.destroy();

  const ratio = target > 0 ? Math.min(intake / target, 1) : 0;
  const remaining = Math.max(target - intake, 0);

  calorieRingChart = new Chart(ctx, {
    type: 'doughnut',
    data: {
      datasets: [{
        data: [intake || 0.1, Math.max(target - intake, 0.1)],
        backgroundColor: [
          ratio >= 1 ? '#F44336' : '#4CAF50',
          '#E0E0E0'
        ],
        borderWidth: 0,
        borderRadius: 6,
        cutout: '75%'
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: {
        legend: { display: false },
        tooltip: { enabled: false }
      },
      events: []
    }
  });
}

// 初始加载
document.addEventListener('DOMContentLoaded', () => {
  loadDashboard();
});
