"""
Pydantic 请求/响应数据模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date as DateType


# ============ 体重模块 ============

class WeightRecordCreate(BaseModel):
    date: str = Field(description="日期，格式 YYYY-MM-DD")
    weight: float = Field(gt=0, description="体重（kg）")
    note: str = ""


class WeightRecordOut(BaseModel):
    id: int
    date: str
    weight: float
    note: str
    created_at: str


# ============ 用户设置 ============

class UserSettingsUpdate(BaseModel):
    height: Optional[float] = Field(None, gt=0, description="身高（cm）")
    target_weight: Optional[float] = Field(None, gt=0, description="目标体重（kg）")
    daily_calorie_target: Optional[int] = Field(None, gt=0, description="每日热量目标（千卡）")
    activity_level: Optional[str] = Field(None, description="活动水平")


class UserSettingsOut(BaseModel):
    id: int
    height: Optional[float]
    target_weight: Optional[float]
    daily_calorie_target: int
    activity_level: str


# ============ 饮食模块 ============

class FoodCreate(BaseModel):
    name: str
    calories_per_100g: float = Field(gt=0)
    protein_per_100g: float = 0.0
    fat_per_100g: float = 0.0
    carbs_per_100g: float = 0.0
    category: str = "other"


class FoodOut(BaseModel):
    id: Optional[int] = None
    name: str
    calories_per_100g: float
    protein_per_100g: float = 0.0
    fat_per_100g: float = 0.0
    carbs_per_100g: float = 0.0
    category: str = "other"


class MealRecordCreate(BaseModel):
    date: str = Field(description="日期 YYYY-MM-DD")
    meal_type: str = Field(description="meal type: breakfast/lunch/dinner/snack")
    food_name: str
    amount: float = Field(gt=0, description="摄入量（g）")
    calories: float = Field(gt=0, description="热量（千卡）")
    protein: float = 0.0
    fat: float = 0.0
    carbs: float = 0.0


class MealRecordOut(BaseModel):
    id: int
    date: str
    meal_type: str
    food_name: str
    amount: float
    calories: float
    protein: float
    fat: float
    carbs: float


# ============ 运动模块 ============

class WorkoutRecordCreate(BaseModel):
    date: str = Field(description="日期 YYYY-MM-DD")
    exercise_type: str
    duration: int = Field(gt=0, description="时长（分钟）")
    intensity: str = "moderate"
    calories_burned: float = Field(gt=0, description="消耗热量（千卡）")
    note: str = ""


class WorkoutRecordOut(BaseModel):
    id: int
    date: str
    exercise_type: str
    duration: int
    intensity: str
    calories_burned: float
    note: str


# ============ 仪表盘 ============

class DashboardOut(BaseModel):
    date: str
    total_calories_in: float
    total_calories_out: float
    net_calories: float
    calorie_target: int
    latest_weight: Optional[float]
    bmi: Optional[float]
    weight_change_7d: Optional[float]


class WeeklySummary(BaseModel):
    avg_daily_calories_in: float
    avg_daily_calories_out: float
    workout_days: int
    weight_trend: List[dict]
