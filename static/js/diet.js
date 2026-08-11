/**
 * 饮食模块 JS
 */

let selectedFood = null; // 当前选中食物 { name, cals, protein, fat, carbs } per 100g

async function loadDietPage() {
  const dateInput = document.getElementById('dietDate');
  if (!dateInput.value) dateInput.value = todayStr();

  const date = dateInput.value;
  await Promise.all([loadDietStats(date), loadMealList(date)]);
}

async function loadDietStats(date) {
  const stats = await API.get(`/api/diet/stats?date=${date}`);
  document.getElementById('dietCalTotal').textContent = stats.total_calories;
  document.getElementById('dietProtein').textContent = stats.total_protein;
  document.getElementById('dietFat').textContent = stats.total_fat;
  document.getElementById('dietCarbs').textContent = stats.total_carbs;
}

async function loadMealList(date) {
  const meals = await API.get(`/api/meals?date=${date}`);
  const container = document.getElementById('mealList');
  if (!container) return;

  if (!meals.length) {
    container.innerHTML = '<div class="empty-state"><div class="empty-icon">🍽️</div><div class="empty-text">今天还没记录饮食</div></div>';
    return;
  }

  const typeNames = { breakfast: '早餐', lunch: '午餐', dinner: '晚餐', snack: '加餐' };
  const typeClasses = { breakfast: 'breakfast', lunch: 'lunch', dinner: 'dinner', snack: 'snack' };

  // 按餐次分组
  const order = ['breakfast', 'lunch', 'dinner', 'snack'];
  let html = '';
  for (const mt of order) {
    const items = meals.filter(m => m.meal_type === mt);
    if (!items.length) continue;
    html += `<div style="margin-bottom:8px"><span class="tag ${typeClasses[mt]}">${typeNames[mt]}</span></div>`;
    html += items.map(m => `
      <div class="list-item">
        <div class="item-info">
          <div class="item-title">${m.food_name}</div>
          <div class="item-sub">${m.amount}g · 蛋白${m.protein}g 脂肪${m.fat}g 碳水${m.carbs}g</div>
        </div>
        <div class="item-value">${Math.round(m.calories)} kcal</div>
        <button class="btn btn-sm btn-danger" style="margin-left:8px" onclick="deleteMeal(${m.id})">删除</button>
      </div>
    `).join('');
  }
  container.innerHTML = html;
}

async function searchFoods() {
  const q = document.getElementById('foodSearch').value.trim();
  const resultsDiv = document.getElementById('searchResults');

  if (!q) {
    resultsDiv.classList.remove('show');
    return;
  }

  const foods = await API.get(`/api/foods?q=${encodeURIComponent(q)}`);
  if (!foods.length) {
    resultsDiv.innerHTML = '<div style="padding:12px;color:#757575;text-align:center">未找到匹配食物</div>';
  } else {
    resultsDiv.innerHTML = foods.slice(0, 10).map(f => `
      <div class="search-result-item" onclick="selectFood('${f.name}', ${f.calories_per_100g}, ${f.protein_per_100g || 0}, ${f.fat_per_100g || 0}, ${f.carbs_per_100g || 0})">
        <span>${f.name}</span>
        <span class="food-cal">${f.calories_per_100g} kcal/100g</span>
      </div>
    `).join('');
  }
  resultsDiv.classList.add('show');
}

function selectFood(name, cals, protein, fat, carbs) {
  selectedFood = { name, cals, protein, fat, carbs };
  document.getElementById('mealFoodName').value = name;
  document.getElementById('foodSearch').value = '';
  document.getElementById('searchResults').classList.remove('show');
  calcMealCalories();
}

function calcMealCalories() {
  if (!selectedFood) return;
  const amount = parseFloat(document.getElementById('mealAmount').value) || 0;
  const factor = amount / 100;
  document.getElementById('mealCalories').value = Math.round(selectedFood.cals * factor);
  document.getElementById('mealProtein').value = (selectedFood.protein * factor).toFixed(1);
  document.getElementById('mealFat').value = (selectedFood.fat * factor).toFixed(1);
  document.getElementById('mealCarbs').value = (selectedFood.carbs * factor).toFixed(1);
}

async function saveMeal() {
  const date = document.getElementById('mealDate').value;
  const mealType = document.getElementById('mealType').value;
  const foodName = document.getElementById('mealFoodName').value;
  const amount = parseFloat(document.getElementById('mealAmount').value);
  const calories = parseFloat(document.getElementById('mealCalories').value);
  const protein = parseFloat(document.getElementById('mealProtein').value) || 0;
  const fat = parseFloat(document.getElementById('mealFat').value) || 0;
  const carbs = parseFloat(document.getElementById('mealCarbs').value) || 0;

  if (!date || !foodName || !amount || !calories) {
    alert('请填写完整信息');
    return;
  }

  await API.post('/api/meals', {
    date, meal_type: mealType, food_name: foodName,
    amount, calories, protein, fat, carbs
  });

  selectedFood = null;
  closeModal('mealModal');
  await loadDietPage();
  await loadDashboard();
}

async function deleteMeal(id) {
  if (!confirm('确定删除该记录吗？')) return;
  await API.del(`/api/meals/${id}`);
  await loadDietPage();
  await loadDashboard();
}

function showMealModal() {
  document.getElementById('mealDate').value = todayStr();
  document.getElementById('mealType').value = 'breakfast';
  document.getElementById('mealFoodName').value = '';
  document.getElementById('foodSearch').value = '';
  document.getElementById('mealAmount').value = 100;
  document.getElementById('mealCalories').value = '';
  document.getElementById('mealProtein').value = 0;
  document.getElementById('mealFat').value = 0;
  document.getElementById('mealCarbs').value = 0;
  document.getElementById('searchResults').classList.remove('show');
  selectedFood = null;
  showModal('mealModal');
}

// 点击外部关闭搜索结果
document.addEventListener('click', function(e) {
  if (!e.target.closest('#mealModal')) {
    const results = document.getElementById('searchResults');
    if (results) results.classList.remove('show');
  }
});
