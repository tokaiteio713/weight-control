"""
体重管理服务
"""
from fastapi import APIRouter, HTTPException
from database import get_db
from models import WeightRecordCreate, WeightRecordOut

router = APIRouter(tags=["体重管理"])


@router.get("/weight", response_model=list[WeightRecordOut])
def get_weight_records(limit: int = 30, offset: int = 0):
    """获取体重记录列表（按日期倒序）"""
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM weight_records ORDER BY date DESC, id DESC LIMIT ? OFFSET ?",
        (limit, offset)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("/weight", response_model=WeightRecordOut)
def add_weight_record(data: WeightRecordCreate):
    """添加体重记录"""
    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO weight_records (date, weight, note) VALUES (?, ?, ?)",
        (data.date, data.weight, data.note)
    )
    conn.commit()
    row = conn.execute("SELECT * FROM weight_records WHERE id = ?", (cursor.lastrowid,)).fetchone()
    conn.close()
    return dict(row)


@router.delete("/weight/{record_id}")
def delete_weight_record(record_id: int):
    """删除体重记录"""
    conn = get_db()
    row = conn.execute("SELECT id FROM weight_records WHERE id = ?", (record_id,)).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="记录不存在")
    conn.execute("DELETE FROM weight_records WHERE id = ?", (record_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@router.get("/weight/stats")
def get_weight_stats(days: int = 30):
    """获取体重统计和趋势数据"""
    conn = get_db()
    rows = conn.execute(
        "SELECT date, weight FROM weight_records ORDER BY date ASC"
    ).fetchall()
    conn.close()

    data = [{"date": r["date"], "weight": r["weight"]} for r in rows]

    # 按天去重（保留每天最新记录）
    seen = {}
    for d in data:
        seen[d["date"]] = d["weight"]
    trend = [{"date": k, "weight": v} for k, v in sorted(seen.items())]

    # 限制天数
    if len(trend) > days:
        trend = trend[-days:]

    latest = trend[-1]["weight"] if trend else None
    first_in_range = trend[0]["weight"] if trend else None
    change = round(latest - first_in_range, 1) if latest and first_in_range else None

    # 计算 BMI（需要用户身高设置）
    conn2 = get_db()
    settings = conn2.execute("SELECT height FROM user_settings LIMIT 1").fetchone()
    conn2.close()
    bmi = None
    if settings and settings["height"] and latest:
        height_m = settings["height"] / 100
        bmi = round(latest / (height_m ** 2), 1)

    return {
        "trend": trend,
        "latest_weight": latest,
        "change": change,
        "bmi": bmi
    }
