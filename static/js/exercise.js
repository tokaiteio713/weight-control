/**
 * 运动模块 JS
 */

async function loadExercisePage() {
  await Promise.all([loadExerciseStats(), loadWorkoutList()]);
}

async function loadExerciseStats() {
  const stats = await API.get('/api/exercise/stats?days=7');
  document.getElementById('exTotalCal').textContent = stats.total_calories;
  document.getElementById('exTotalMin').textContent = stats.total_duration;
  document.getElementById('exDays').textContent = stats.workout_days;
}

async function loadWorkoutList() {
  const workouts = await API.get('/api/workouts?limit=30');
  const container = document.getElementById('workoutList');
  if (!container) return;

  if (!workouts.length) {
    container.innerHTML = '<div class="empty-state"><div class="empty-icon">🏃</div><div class="empty-text">暂无运动记录</div></div>';
    return;
  }

  const intensityLabels = { low: '轻度', moderate: '中度', high: '高强度' };

  container.innerHTML = workouts.slice(0, 20).map(w => `
    <div class="list-item">
      <div class="item-info">
        <div class="item-title">${w.exercise_type}</div>
        <div class="item-sub">${formatDate(w.date)} · ${w.duration}分钟 · ${intensityLabels[w.intensity] || w.intensity}</div>
      </div>
      <div class="item-value">${Math.round(w.calories_burned)} kcal</div>
      <button class="btn btn-sm btn-danger" style="margin-left:8px" onclick="deleteWorkout(${w.id})">删除</button>
    </div>
  `).join('');
}

async function loadExerciseGrid() {
  const exercises = await API.get('/api/exercises');
  const grid = document.getElementById('exerciseGrid');
  if (!grid) return;

  const icons = { '跑步': '🏃', '步行': '🚶', '骑行': '🚴', '跳绳': '🪢', '游泳': '🏊', '器械': '🏋️', '其他': '💪' };

  grid.innerHTML = exercises.map(ex => {
    const icon = icons[ex.category] || '🏃';
    return `
      <div class="exercise-item" data-name="${ex.name}" data-met="${ex.met}" onclick="selectExercise(this, '${ex.name}', ${ex.met})">
        <div class="ex-icon">${icon}</div>
        <div class="ex-name">${ex.name.split('（')[0]}</div>
        <div class="ex-met">MET ${ex.met}</div>
      </div>
    `;
  }).join('');
}

function selectExercise(el, name, met) {
  document.querySelectorAll('.exercise-item').forEach(e => e.classList.remove('selected'));
  el.classList.add('selected');
  document.getElementById('selectedExercise').value = name;
  document.getElementById('selectedMET').value = met;
  calcWorkoutCalories();
}

async function calcWorkoutCalories() {
  const met = parseFloat(document.getElementById('selectedMET').value);
  const duration = parseInt(document.getElementById('workoutDuration').value) || 0;
  const intensity = document.getElementById('workoutIntensity').value;

  if (!met || !duration) return;

  // 先获取用户体重
  const settings = await API.get('/api/settings');
  const weight = (await API.get('/api/weight/stats?days=1')).latest_weight || 70;

  const intensityFactor = { low: 0.85, moderate: 1.0, high: 1.2 };
  const calories = met * weight * (duration / 60) * intensityFactor[intensity];
  document.getElementById('workoutCalories').value = Math.round(calories);
}

async function saveWorkout() {
  const date = document.getElementById('workoutDate').value;
  const exerciseType = document.getElementById('selectedExercise').value;
  const duration = parseInt(document.getElementById('workoutDuration').value);
  const intensity = document.getElementById('workoutIntensity').value;
  const calories = parseFloat(document.getElementById('workoutCalories').value);
  const note = document.getElementById('workoutNote').value;

  if (!date || !exerciseType || !duration || !calories) {
    alert('请填写完整信息并选择运动类型');
    return;
  }

  await API.post('/api/workouts', {
    date, exercise_type: exerciseType, duration, intensity,
    calories_burned: calories, note
  });

  closeModal('workoutModal');
  await loadExercisePage();
  await loadDashboard();
}

async function deleteWorkout(id) {
  if (!confirm('确定删除该记录吗？')) return;
  await API.del(`/api/workouts/${id}`);
  await loadExercisePage();
  await loadDashboard();
}
