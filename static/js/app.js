/**
 * 公共 JS — 导航、API 封装、工具函数
 */

const API = {
  async get(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  async post(url, data) {
    const res = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  async put(url, data) {
    const res = await fetch(url, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  },
  async del(url) {
    const res = await fetch(url, { method: 'DELETE' });
    if (!res.ok) throw new Error(await res.text());
    return res.json();
  }
};

function todayStr() {
  const d = new Date();
  return d.toISOString().split('T')[0];
}

function formatDate(dateStr) {
  if (!dateStr) return '';
  const parts = dateStr.split('-');
  return `${parts[1]}/${parts[2]}`;
}

function switchPage(name) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));

  const page = document.getElementById(`page-${name}`);
  if (page) page.classList.add('active');

  const nav = document.querySelector(`.nav-item[data-page="${name}"]`);
  if (nav) nav.classList.add('active');

  const titles = { dashboard: '仪表盘', weight: '体重管理', diet: '饮食记录', exercise: '运动计划' };
  document.getElementById('headerTitle').textContent = titles[name] || '';

  if (name === 'dashboard') loadDashboard();
  if (name === 'weight') loadWeightPage();
  if (name === 'diet') loadDietPage();
  if (name === 'exercise') loadExercisePage();
}

function closeModal(id) {
  document.getElementById(id).classList.remove('show');
}

function showModal(id) {
  document.getElementById(id).classList.add('show');
}

function showSettings() {
  API.get('/api/settings').then(s => {
    document.getElementById('setHeight').value = s.height || '';
    document.getElementById('setTargetWeight').value = s.target_weight || '';
    document.getElementById('setCalTarget').value = s.daily_calorie_target || 2000;
    document.getElementById('setActivity').value = s.activity_level || 'moderate';
    showModal('settingsModal');
  });
}

async function saveSettings() {
  const data = {
    height: parseFloat(document.getElementById('setHeight').value) || null,
    target_weight: parseFloat(document.getElementById('setTargetWeight').value) || null,
    daily_calorie_target: parseInt(document.getElementById('setCalTarget').value) || 2000,
    activity_level: document.getElementById('setActivity').value
  };
  await API.put('/api/settings', data);
  closeModal('settingsModal');
  loadDashboard();
}

function quickAddMeal() {
  document.getElementById('mealDate').value = todayStr();
  document.getElementById('mealType').value = 'breakfast';
  document.getElementById('mealFoodName').value = '';
  document.getElementById('mealAmount').value = 100;
  document.getElementById('mealCalories').value = '';
  document.getElementById('mealProtein').value = 0;
  document.getElementById('mealFat').value = 0;
  document.getElementById('mealCarbs').value = 0;
  document.getElementById('searchResults').classList.remove('show');
  showModal('mealModal');
}

function quickAddWorkout() {
  document.getElementById('workoutDate').value = todayStr();
  document.getElementById('workoutIntensity').value = 'moderate';
  document.getElementById('workoutDuration').value = 30;
  document.getElementById('workoutCalories').value = '';
  document.getElementById('workoutNote').value = '';
  document.getElementById('selectedExercise').value = '';
  document.getElementById('selectedMET').value = '';
  document.querySelectorAll('.exercise-item').forEach(e => e.classList.remove('selected'));
  loadExerciseGrid();
  showModal('workoutModal');
}
