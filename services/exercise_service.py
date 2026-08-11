"""
运动管理服务
"""
import json
import os
from fastapi import APIRouter, HTTPException, Query
from database import get_db
from models import WorkoutRecordCreate, WorkoutRecordOut

router = APIRouter(tags=["运动管理"])

# 加载运动类型库
DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
with open(os.path.join(DATA_DIR, "exercise_db.json"), encoding="utf-8") as f:
    EXERCISE_TYPES = json.load(f)


@router.get("/exercises")
def get_exercises():
    """获取运动类型库（含 MET 值）"""
    return EXERCISE_TYPES


@router.get("/workouts", response_model=list[WorkoutRecordOut])
def get_workouts(date: str = Query(None, description="日期 YYYY-MM-DD，不传则返回全部")):
    """获取运动记录"""
    conn = get_db()
    if date:
        rows = conn.execute(
            "SELECT * FROM workout_records WHERE date = ? ORDER BY id DESC",
            (date,)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM workout_records ORDER BY date DESC, id DESC LIMIT 50"
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("/workouts", response_model=WorkoutRecordOut)
def add_workout(data: WorkoutRecordCreate):
    """添加运动记录"""
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO workout_records (date, exercise_type, duration, intensity, calories_burned, note) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (data.date, data.exercise_type, data.duration, data.intensity, data.calories_burned, data.note)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM workout_records WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.delete("/workouts/{record_id}")
def delete_workout(record_id: int):
    """删除运动记录"""
    conn = get_db()
    row = conn.execute("SELECT id FROM workout_records WHERE id = ?", (record_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="记录不存在")
    conn.execute("DELETE FROM workout_records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@router.get("/exercise/stats")
def get_exercise_stats(days: int = 7):
    """获取运动统计（近 N 天）"""
    conn = get_db()
    rows = conn.execute(
        "SELECT date, exercise_type, duration, calories_burned FROM workout_records "
        "WHERE date >= date('now', ?) ORDER BY date ASC",
        (f"-{days} days",)
    ).fetchall()
    conn.close()

    total_calories = sum(r["calories_burned"] for r in rows)
    total_duration = sum(r["duration"] for r in rows)
    workout_days = len(set(r["date"] for r in rows))

    # 按运动类型统计
    by_type = {}
    for r in rows:
        t = r["exercise_type"]
        if t not in by_type:
            by_type[t] = {"calories": 0, "duration": 0, "count": 0}
        by_type[t]["calories"] += r["calories_burned"]
        by_type[t]["duration"] += r["duration"]
        by_type[t]["count"] += 1

    return {
        "total_calories": round(total_calories),
        "total_duration": total_duration,
        "workout_days": workout_days,
        "by_type": by_type,
        "daily": [{"date": r["date"], "calories": r["calories_burned"],
                    "duration": r["duration"], "type": r["exercise_type"]} for r in rows]
    }
