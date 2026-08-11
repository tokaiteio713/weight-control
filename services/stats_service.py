"""
统计与仪表盘服务
"""
from fastapi import APIRouter, Query
from database import get_db

router = APIRouter(tags=["仪表盘"])


@router.get("/settings")
def get_settings():
    """获取用户设置"""
    conn = get_db()
    row = conn.execute("SELECT * FROM user_settings LIMIT 1").fetchone()
    conn.close()
    return dict(row) if row else {}


@router.put("/settings")
def update_settings(data: dict):
    """更新用户设置"""
    conn = get_db()
    fields = []
    values = []
    for key in ["height", "target_weight", "daily_calorie_target", "activity_level"]:
        if key in data and data[key] is not None:
            fields.append(f"{key} = ?")
            values.append(data[key])
    if fields:
        values.append(1)  # WHERE id = 1
        conn.execute(f"UPDATE user_settings SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", values)
        conn.commit()
    row = conn.execute("SELECT * FROM user_settings LIMIT 1").fetchone()
    conn.close()
    return dict(row)


@router.get("/dashboard")
def get_dashboard(date: str = Query(None, description="日期 YYYY-MM-DD，不传使用今天")):
    """获取仪表盘今日综合数据"""
    from datetime import date as DateType
    if not date:
        date = DateType.today().isoformat()

    conn = get_db()

    # 今日摄入热量
    intake = conn.execute(
        "SELECT COALESCE(SUM(calories), 0) FROM meal_records WHERE date = ?", (date,)
    ).fetchone()[0]

    # 今日运动消耗
    burned = conn.execute(
        "SELECT COALESCE(SUM(calories_burned), 0) FROM workout_records WHERE date = ?", (date,)
    ).fetchone()[0]

    # 用户设置
    settings = conn.execute("SELECT * FROM user_settings LIMIT 1").fetchone()

    # 最新体重
    weight_row = conn.execute(
        "SELECT weight, date FROM weight_records ORDER BY date DESC, id DESC LIMIT 1"
    ).fetchone()

    # 7天前体重变化
    weight_7d_ago = conn.execute(
        "SELECT weight FROM weight_records WHERE date <= date(?, '-7 days') ORDER BY date DESC LIMIT 1",
        (date,)
    ).fetchone()

    conn.close()

    latest_weight = weight_row["weight"] if weight_row else None
    weight_change = None
    if latest_weight and weight_7d_ago:
        weight_change = round(latest_weight - weight_7d_ago["weight"], 1)

    # BMI
    bmi = None
    if settings and settings["height"] and latest_weight:
        height_m = settings["height"] / 100
        bmi = round(latest_weight / (height_m ** 2), 1)

    calorie_target = settings["daily_calorie_target"] if settings else 2000

    return {
        "date": date,
        "total_calories_in": round(intake),
        "total_calories_out": round(burned),
        "net_calories": round(intake - burned),
        "calorie_target": calorie_target,
        "latest_weight": latest_weight,
        "bmi": bmi,
        "weight_change_7d": weight_change
    }


@router.get("/dashboard/weekly")
def get_weekly_summary():
    """获取本周概览"""
    from datetime import date as DateType, timedelta
    today = DateType.today()
    week_start = today - timedelta(days=today.weekday())
    week_start_str = week_start.isoformat()
    today_str = today.isoformat()

    conn = get_db()

    # 本周日均摄入
    intake_row = conn.execute(
        "SELECT COALESCE(AVG(daily_cal), 0) FROM ("
        "SELECT date, SUM(calories) AS daily_cal FROM meal_records "
        "WHERE date >= ? AND date <= ? GROUP BY date)",
        (week_start_str, today_str)
    ).fetchone()

    # 本周日均消耗
    burn_row = conn.execute(
        "SELECT COALESCE(AVG(daily_cal), 0) FROM ("
        "SELECT date, SUM(calories_burned) AS daily_cal FROM workout_records "
        "WHERE date >= ? AND date <= ? GROUP BY date)",
        (week_start_str, today_str)
    ).fetchone()

    # 运动天数
    workout_days = conn.execute(
        "SELECT COUNT(DISTINCT date) FROM workout_records WHERE date >= ? AND date <= ?",
        (week_start_str, today_str)
    ).fetchone()[0]

    # 体重趋势（本周）
    weight_rows = conn.execute(
        "SELECT date, weight FROM weight_records WHERE date >= ? AND date <= ? ORDER BY date ASC",
        (week_start_str, today_str)
    ).fetchall()

    conn.close()

    # 按天去重体重
    seen = {}
    for r in weight_rows:
        seen[r["date"]] = r["weight"]
    weight_trend = [{"date": k, "weight": v} for k, v in sorted(seen.items())]

    return {
        "avg_daily_calories_in": round(intake_row[0]),
        "avg_daily_calories_out": round(burn_row[0]),
        "workout_days": workout_days,
        "weight_trend": weight_trend
    }
