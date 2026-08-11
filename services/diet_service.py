"""
饮食管理服务
"""
import json
import os
from fastapi import APIRouter, HTTPException, Query
from database import get_db
from models import FoodCreate, FoodOut, MealRecordCreate, MealRecordOut

router = APIRouter(tags=["饮食管理"])

# 加载预置食物数据库
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
with open(os.path.join(DATA_DIR, "food_db.json"), encoding="utf-8") as f:
    PRESET_FOODS = json.load(f)


def _search_preset_foods(q: str = None, category: str = None, limit: int = 50):
    """搜索预置食物"""
    results = PRESET_FOODS
    if q:
        q_lower = q.lower()
        results = [f for f in results if q_lower in f["name"].lower()]
    if category:
        results = [f for f in results if f.get("category") == category]
    return results[:limit]


@router.get("/foods", response_model=list[FoodOut])
def get_foods(q: str = Query(None, description="搜索关键词"),
              category: str = Query(None, description="分类筛选"),
              include_custom: bool = True):
    """搜索食物库（预置 + 自定义）"""
    results = _search_preset_foods(q, category)

    if include_custom:
        conn = get_db()
        query_sql = "SELECT * FROM custom_foods WHERE 1=1"
        params = []
        if q:
            query_sql += " AND name LIKE ?"
            params.append(f"%{q}%")
        if category:
            query_sql += " AND category = ?"
            params.append(category)
        query_sql += " LIMIT 50"
        custom_rows = conn.execute(query_sql, params).fetchall()
        conn.close()
        for row in custom_rows:
            results.append({
                "id": row["id"],
                "name": row["name"],
                "calories_per_100g": row["calories_per_100g"],
                "protein_per_100g": row["protein_per_100g"],
                "fat_per_100g": row["fat_per_100g"],
                "carbs_per_100g": row["carbs_per_100g"],
                "category": row["category"]
            })

    return results


@router.post("/foods", response_model=FoodOut)
def add_custom_food(data: FoodCreate):
    """添加自定义食物"""
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO custom_foods (name, calories_per_100g, protein_per_100g, fat_per_100g, carbs_per_100g, category) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (data.name, data.calories_per_100g, data.protein_per_100g, data.fat_per_100g, data.carbs_per_100g, data.category)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM custom_foods WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.get("/meals", response_model=list[MealRecordOut])
def get_meals(date: str = Query(description="日期 YYYY-MM-DD")):
    """获取某日饮食记录"""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM meal_records WHERE date = ? ORDER BY meal_type, id DESC",
        (date,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("/meals", response_model=MealRecordOut)
def add_meal(data: MealRecordCreate):
    """添加饮食记录"""
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO meal_records (date, meal_type, food_name, amount, calories, protein, fat, carbs) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (data.date, data.meal_type, data.food_name, data.amount,
         data.calories, data.protein, data.fat, data.carbs)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM meal_records WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.delete("/meals/{record_id}")
def delete_meal(record_id: int):
    """删除饮食记录"""
    conn = get_db()
    row = conn.execute("SELECT id FROM meal_records WHERE id = ?", (record_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="记录不存在")
    conn.execute("DELETE FROM meal_records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@router.get("/diet/stats")
def get_diet_stats(date: str = Query(description="日期 YYYY-MM-DD")):
    """获取某日营养统计"""
    conn = get_db()
    row = conn.execute(
        "SELECT COALESCE(SUM(calories),0) AS total_calories, "
        "COALESCE(SUM(protein),0) AS total_protein, "
        "COALESCE(SUM(fat),0) AS total_fat, "
        "COALESCE(SUM(carbs),0) AS total_carbs "
        "FROM meal_records WHERE date = ?",
        (date,)
    ).fetchone()

    # 按餐次统计
    meal_breakdown = conn.execute(
        "SELECT meal_type, COALESCE(SUM(calories),0) AS calories FROM meal_records "
        "WHERE date = ? GROUP BY meal_type",
        (date,)
    ).fetchall()
    conn.close()

    return {
        "date": date,
        "total_calories": round(row["total_calories"]),
        "total_protein": round(row["total_protein"], 1),
        "total_fat": round(row["total_fat"], 1),
        "total_carbs": round(row["total_carbs"], 1),
        "meal_breakdown": {m["meal_type"]: m["calories"] for m in meal_breakdown}
    }
