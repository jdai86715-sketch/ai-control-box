"""Simulated building energy usage and lighting scenes.

Same simulated-home convention as the existing plugins: fixed,
deterministic readings, clearly labelled simulated in the returned
message, so a demo never pretends to read a real meter.
"""

from agent.tools.runtime import ToolResult


ROOM_NAMES = {"bedroom": "卧室", "living room": "客厅", "kitchen": "厨房"}

# Simulated average load (W) and typical daily run time (h) per room.
ROOM_ENERGY = {
    "bedroom": {"power_w": 85, "hours_per_day": 6.5},
    "living room": {"power_w": 210, "hours_per_day": 8.0},
    "kitchen": {"power_w": 160, "hours_per_day": 4.0},
}

PERIOD_DAYS = {"today": 1, "week": 7, "month": 30}
PERIOD_LABELS = {"today": "今天", "week": "本周", "month": "本月"}

SCENES = {
    "reading": {"label": "阅读", "settings": [("living room", 100), ("bedroom", 80)]},
    "movie": {"label": "观影", "settings": [("living room", 20), ("bedroom", 10)]},
    "sleep": {"label": "睡眠", "settings": [("bedroom", 10), ("living room", 10)]},
    "study": {"label": "学习", "settings": [("bedroom", 100), ("living room", 80)]},
    "dinner": {"label": "用餐", "settings": [("kitchen", 100), ("living room", 60)]},
}


def _room_label(room: str) -> str:
    key = room.lower()
    if key not in ROOM_NAMES:
        raise ValueError("room must be one of bedroom, living room, kitchen")
    return ROOM_NAMES[key]


def get_energy_usage(room: str | None = None, period: str = "today") -> ToolResult:
    if period not in PERIOD_DAYS:
        raise ValueError("period must be one of today, week, month")
    days = PERIOD_DAYS[period]
    rooms = [room.lower()] if room else list(ROOM_ENERGY)
    if room:
        _room_label(room)
    rows = []
    total_kwh = 0.0
    total_power = 0
    for key in rooms:
        spec = ROOM_ENERGY[key]
        kwh = round(spec["power_w"] * spec["hours_per_day"] * days / 1000, 2)
        total_kwh += kwh
        total_power += spec["power_w"]
        rows.append({"room": ROOM_NAMES[key], "power_w": spec["power_w"], "energy_kwh": kwh})
    total_kwh = round(total_kwh, 2)
    scope = _room_label(room) if room else "全屋"
    data = {"scope": scope, "period": period, "energy_kwh": total_kwh, "power_w": total_power, "rooms": rows, "simulated": True}
    return ToolResult(True, "energy.read", data, f"{scope}{PERIOD_LABELS[period]}模拟用电 {total_kwh} kWh（平均功率 {total_power} W，模拟数据）")


def set_lighting_scene(scene: str) -> ToolResult:
    key = scene.lower()
    if key not in SCENES:
        raise ValueError("scene must be one of reading, movie, sleep, study, dinner")
    preset = SCENES[key]
    settings = [{"room": ROOM_NAMES[room], "brightness": brightness} for room, brightness in preset["settings"]]
    detail = "、".join(f"{item['room']}灯 {item['brightness']}%" for item in settings)
    data = {"scene": key, "scene_zh": preset["label"], "settings": settings, "simulated": True}
    return ToolResult(True, "lighting.scene", data, f"已切换到{preset['label']}场景（模拟）：{detail}")
