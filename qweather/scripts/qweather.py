#!/usr/bin/env python3
"""
和风天气 API 简单调用示例
使用方式: python qweather.py <city_name>

API Key 需要存储在 .env 文件中:
QWEATHER_KEY=your_key_here
"""

import os
import gzip
import sys
import json
import urllib.request
import urllib.parse
from pathlib import Path
import datetime

API_HOST = os.environ.get("QWEATHER_HOST", "api.qweather.com")
API_BASE_URL = f"https://{API_HOST}" if not API_HOST.startswith("http") else API_HOST


def parse_time_keywords(query: str) -> tuple[str, int]:
    """解析用户查询中的时间关键词，返回(时间描述, 天数偏移)"""
    today = datetime.date.today()
    weekday = today.weekday()

    if "明天" in query:
        return "明天", 1
    elif "后天" in query:
        return "后天", 2
    elif "大后天" in query:
        return "大后天", 3
    elif "下周" in query:
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        for i, w in enumerate(weekdays):
            if w in query:
                days_until = (7 - weekday + i) if i > weekday else (i - weekday + 7)
                return f"下周{w}", days_until
        return "下周", 7
    elif "今天" in query or "现在" in query or "实时" in query:
        return "今天", 0
    else:
        return "今天", 0


def parse_activity(query: str) -> str | None:
    """解析用户查询中的活动关键词，返回活动类型"""
    activities = {
        "钓鱼": "6",
        "洗车": "1",
        "穿衣": "2",
        "感冒": "3",
        "紫外线": "5",
        "运动": "8",
        "旅游": "9",
        "舒适度": "10",
        "晾晒": "11",
        "过敏": "12",
    }
    for activity, type_id in activities.items():
        if activity in query:
            return type_id
    return None


def get_living_index(key: str, location_id: str, type_id: str) -> dict:
    """获取生活指数"""
    url = (
        f"{API_BASE_URL}/v7/indices/1d?location={location_id}&type={type_id}&key={key}"
    )
    return fetch_json(url)


def load_config() -> tuple[str, str]:
    """从 .env 文件加载 API Key 和 Host"""
    env_path = Path(__file__).parent.parent / ".env"
    key = None
    host = None
    if env_path.exists():
        for line in env_path.read_text().strip().split("\n"):
            if line.startswith("QWEATHER_KEY="):
                key = line.split("=", 1)[1].strip()
            elif line.startswith("QWEATHER_HOST="):
                host = line.split("=", 1)[1].strip()

    key = key or os.environ.get("QWEATHER_KEY")
    host = host or os.environ.get("QWEATHER_HOST") or "api.qweather.com"

    if not key:
        print("错误: 请在 .env 文件中设置 QWEATHER_KEY=your_key 或环境变量中设置")
        sys.exit(1)

    return key, host


def fetch_json(url: str) -> dict:
    """发起请求并处理 gzip 响应"""
    req = urllib.request.Request(url)
    req.add_header("Accept-Encoding", "gzip")
    with urllib.request.urlopen(req) as resp:
        content = resp.read()
        if resp.info().get("Content-Encoding") == "gzip":
            content = gzip.decompress(content)
        return json.loads(content)


def city_lookup(key: str, city: str) -> str | None:
    """城市搜索，获取LocationID"""
    url = f"{API_BASE_URL}/geo/v2/city/lookup?location={urllib.parse.quote(city)}&range=cn&key={key}"
    print(url)
    data = fetch_json(url)
    if data.get("code") == "200" and data.get("location"):
        return data["location"][0]["id"]
    return None


def get_weather(key: str, location_id: str, forecast_type: str = "now") -> dict:
    """获取天气预报"""
    endpoints = {
        "now": "/v7/weather/now",
        "3d": "/v7/weather/3d",
        "7d": "/v7/weather/7d",
        "15d": "/v7/weather/15d",
        "24h": "/v7/weather/24h",
    }
    endpoint = endpoints.get(forecast_type, "/v7/weather/now")
    url = f"{API_BASE_URL}{endpoint}?location={location_id}&key={key}"
    return fetch_json(url)


def print_forecast_3d(data: dict, city: str):
    """打印3天预报"""
    if data.get("code") != "200":
        print(f"获取预报失败: {data}")
        return
    print(f"\n{city} 3天预报:")
    for day in data.get("daily", []):
        precip = day.get("precip", "0")
        print(
            f"  {day['fxDate']}: {day['textDay']} -> {day['textNight']}, "
            f"温度 {day['tempMin']}°C ~ {day['tempMax']}°C, "
            f"风力 {day['windScaleDay']}级, 降水{precip}mm"
        )


def print_forecast_7d(data: dict, city: str):
    """打印7天预报"""
    if data.get("code") != "200":
        print(f"获取预报失败: {data}")
        return
    print(f"\n{city} 7天预报:")
    for day in data.get("daily", []):
        precip = day.get("precip", "0")
        print(
            f"  {day['fxDate']}: {day['textDay']} -> {day['textNight']}, "
            f"温度 {day['tempMin']}°C ~ {day['tempMax']}°C, "
            f"风力 {day['windScaleDay']}级, 降水{precip}mm"
        )


def print_forecast_15d(data: dict, city: str):
    """打印15天预报"""
    if data.get("code") != "200":
        print(f"获取预报失败: {data}")
        return
    print(f"\n{city} 15天预报:")
    for day in data.get("daily", []):
        precip = day.get("precip", "0")
        print(
            f"  {day['fxDate']}: {day['textDay']} -> {day['textNight']}, "
            f"温度 {day['tempMin']}°C ~ {day['tempMax']}°C, "
            f"风力 {day['windScaleDay']}级, 降水{precip}mm"
        )


def print_forecast_24h(data: dict, city: str):
    """打印24小时预报"""
    if data.get("code") != "200":
        print(f"获取预报失败: {data}")
        return
    print(f"\n{city} 24小时预报:")
    for hour in data.get("hourly", []):
        print(
            f"  {hour['fxTime']}: {hour['text']}, "
            f"{hour['temp']}°C, {hour['windDir']} {hour['windScale']}级"
        )


def print_activity_forecast(
    key: str,
    location_id: str,
    city: str,
    time_desc: str,
    day_offset: int,
    activity_type: str,
    activity_name: str,
):
    """打印活动相关天气预报"""
    weather = get_weather(key, location_id, "7d")
    if weather.get("code") != "200":
        print(f"获取天气失败: {weather}")
        return

    index_data = get_living_index(key, location_id, activity_type)

    daily = weather.get("daily", [])
    if day_offset >= len(daily):
        print(f"没有{time_desc}的预报数据")
        return

    day = daily[day_offset]
    day_weather = f"{day['textDay']}, {day['tempMin']}°C ~ {day['tempMax']}°C"

    index_result = ""
    if index_data.get("code") == "200" and index_data.get("daily"):
        idx = (
            index_data["daily"][day_offset]
            if day_offset < len(index_data["daily"])
            else index_data["daily"][0]
        )
        index_result = f"\n  {activity_name}指数: {idx.get('category', 'N/A')} - {idx.get('text', '')}"

    print(f"\n{city} {time_desc} {activity_name}建议:")
    print(f"  天气: {day_weather}")
    print(f"  风力: {day['windScaleDay']}级")
    print(f"  降水量: {day.get('precip', '0')}mm{index_result}")


def print_future_day(data: dict, city: str, day_offset: int, time_desc: str):
    """打印指定偏移天的天气"""
    if data.get("code") != "200":
        print(f"获取天气失败: {data}")
        return
    daily = data.get("daily", [])
    if day_offset >= len(daily):
        print(f"没有{time_desc}的预报数据")
        return
    day = daily[day_offset]
    precip = day.get("precip", "0")
    print(f"\n{city} {time_desc}天气 ({day['fxDate']}):")
    print(f"  白天: {day['textDay']}, 夜间: {day['textNight']}")
    print(f"  温度: {day['tempMin']}°C ~ {day['tempMax']}°C")
    print(f"  风力: {day['windScaleDay']}级")
    print(f"  降水量: {precip}mm")
    print(f"  日出: {day.get('sunrise', 'N/A')}, 日落: {day.get('sunset', 'N/A')}")


def print_future_week(data: dict, city: str, start_offset: int, time_desc: str):
    """打印下周(或多天)的天气"""
    if data.get("code") != "200":
        print(f"获取天气失败: {data}")
        return
    daily = data.get("daily", [])
    end_offset = min(start_offset + 7, len(daily))
    if start_offset >= len(daily):
        print(f"没有{time_desc}的预报数据")
        return
    print(f"\n{city} {time_desc}天气预报:")
    for i in range(start_offset, end_offset):
        day = daily[i]
        weekday_names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        try:
            dt = datetime.datetime.strptime(day["fxDate"], "%Y-%m-%d")
            weekday = weekday_names[dt.weekday()]
        except:
            weekday = ""
        precip = day.get("precip", "0")
        print(
            f"  {day['fxDate']} {weekday}: {day['textDay']} -> {day['textNight']}, "
            f"{day['tempMin']}°C ~ {day['tempMax']}°C, {day['windScaleDay']}级, 降水{precip}mm"
        )


def main():
    if len(sys.argv) < 2:
        print("Usage: python qweather.py <city_name> [时间词|预报类型] [活动]")
        print("  时间词: 今天, 明天, 后天, 大后天, 下周")
        print("  预报类型: now, 3d, 7d, 15d, 24h")
        print("  活动: 钓鱼, 洗车, 穿衣, 运动, 旅游, 紫外线等")
        print("示例: python qweather.py 北京 7d")
        print("      python qweather.py 杭州 明天")
        print("      python qweather.py 杭州 明天 钓鱼")
        sys.exit(1)

    city = sys.argv[1]
    forecast_arg = sys.argv[2] if len(sys.argv) > 2 else "now"
    activity_arg = sys.argv[3] if len(sys.argv) > 3 else None

    key, host = load_config()
    global API_BASE_URL
    API_BASE_URL = f"https://{host}" if not host.startswith("http") else host

    location_id = city_lookup(key, city)
    if not location_id:
        print(f"未找到城市: {city}")
        sys.exit(1)

    time_desc, day_offset = parse_time_keywords(forecast_arg)

    activity_type = parse_activity(activity_arg) if activity_arg else None
    activity_names = {
        "6": "钓鱼",
        "1": "洗车",
        "2": "穿衣",
        "3": "感冒",
        "5": "紫外线",
        "8": "运动",
        "9": "旅游",
        "10": "舒适度",
        "11": "晾晒",
        "12": "过敏",
    }
    activity_name = (
        activity_names.get(activity_type, activity_arg or "") if activity_type else ""
    )

    if activity_type and day_offset >= 0:
        print_activity_forecast(
            key, location_id, city, time_desc, day_offset, activity_type, activity_name
        )
        return

    if day_offset > 0:
        if time_desc == "下周":
            weather = get_weather(key, location_id, "15d")
            print_future_week(weather, city, day_offset, time_desc)
        else:
            forecast_type = "15d" if day_offset >= 7 else "7d"
            weather = get_weather(key, location_id, forecast_type)
            print_future_day(weather, city, day_offset, time_desc)
    elif forecast_arg in ["3d", "7d", "15d", "24h"]:
        weather = get_weather(key, location_id, forecast_arg)
        if forecast_arg == "3d":
            print_forecast_3d(weather, city)
        elif forecast_arg == "7d":
            print_forecast_7d(weather, city)
        elif forecast_arg == "15d":
            print_forecast_15d(weather, city)
        elif forecast_arg == "24h":
            print_forecast_24h(weather, city)
    else:
        # 实时天气
        weather = get_weather(key, location_id, "now")
        if weather.get("code") == "200":
            now = weather["now"]
            print(f"\n{city} 实时天气:")
            print(f"  温度: {now['temp']}°C")
            print(f"  体感: {now['feelsLike']}°C")
            print(f"  天气: {now['text']}")
            print(f"  风向: {now['windDir']} {now['windScale']}级")
            print(f"  湿度: {now['humidity']}%")
            print(f"  能见度: {now['vis']}km")
        else:
            print(f"获取天气失败: {weather}")


if __name__ == "__main__":
    main()
