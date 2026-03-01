---
name: qweather
description: 和风天气API调用技能。用于获取中国及全球城市的天气数据，包括实时天气、预报、空气质量等信息。触发场景：(1) 查询某城市天气 (2) 获取天气预报 (3) 查询空气质量 (4) 获取生活指数 (5) 查询分钟级降雨预报 (6) 查询未来天气（如"明天杭州天气"）
---

# 和风天气 API

## 快速开始

### 前置要求

1. 在[和风天气控制台](https://console.qweather.com)注册账号
2. 创建项目获取 Key
3. API Host: `https://api.qweather.com` (标准版) 或 `https://devapi.qweather.com` (开发版)

### 认证

和风天气使用 API Key 认证，Key 通过 Query 参数传递：

```
?key=YOUR_KEY
?host=YOUR_HOST
```

建议将 Key 和 host 存储在 `.env` 文件中，不要硬编码在代码中。

## 自然语言查询未来天气

### 处理流程

当用户输入包含未来时间的天气查询时（如"明天杭州天气"、"后天北京天气如何"、"下周杭州天气"），按以下步骤处理：

#### 1. 解析用户输入

从用户查询中提取：
- **城市名称**：从查询中识别城市名（如"杭州"、"北京"、"上海"）
- **时间关键词**：识别查询的是哪天
  - "今天" / "现在" → 实时天气 (`now`)
  - "明天" → 第2天预报
  - "后天" → 第3天预报
  - "大后天" → 第4天预报
  - "下周" → 第8天预报（下周第一天）
  - "下周一" ~ "下周日" → 下周具体某天
  - "X号" / "X日" → 具体日期

#### 2. 调用 API

根据查询的天数选择合适的API：
- 1-7天：使用 `7天预报` API
- 8-15天：使用 `15天预报` API

```
GET /v7/weather/7d?location=LOCATION_ID   # 1-7天
GET /v7/weather/15d?location=LOCATION_ID  # 1-15天
```

返回的 `daily` 数组包含预报数据：
- `daily[0]` = 今天
- `daily[1]` = 明天
- `daily[2]` = 后天
- 以此类推

#### 3. 返回结果

根据解析的时间，从返回数据中提取对应日期的天气信息：

```json
{
  "fxDate": "2026-02-28",
  "tempMax": "10",
  "tempMin": "2",
  "textDay": "多云",
  "textNight": "阴",
  "windScaleDay": "1-3级"
}
```

### 代码示例

```python
import datetime

def parse_time_from_query(query: str) -> tuple[str, int]:
    """解析用户查询中的时间信息"""
    today = datetime.date.today()
    
    if "明天" in query:
        return "明天", 1
    elif "后天" in query:
        return "后天", 2
    elif "大后天" in query:
        return "大后天", 3
    elif "今天" in query or "现在" in query:
        return "今天", 0
    else:
        return "今天", 0

def get_future_weather(city: str, days_ahead: int) -> dict:
    """获取未来天气"""
    # 1. 搜索城市获取 LocationID
    location_id = city_lookup(city)
    
    # 2. 获取7天预报
    forecast = get_forecast_7d(location_id)
    
    # 3. 返回对应天数的数据
    return forecast["daily"][days_ahead]
```

### 查询示例

| 用户输入 | 解析结果 | API调用 | 返回 |
|---------|---------|--------|------|
| "查询杭州天气" | 城市:杭州, 时间:今天 | `now` | 实时天气 |
| "明天杭州天气" | 城市:杭州, 时间:明天 | `7d` → `daily[1]` | 明天预报 |
| "后天北京天气如何" | 城市:北京, 时间:后天 | `7d` → `daily[2]` | 后天预报 |
| "下周杭州天气" | 城市:杭州, 时间:下周 | `15d` → `daily[7-13]` | 下周7天预报 |
| "下周三上海天气" | 城市:上海, 时间:下周三 | `15d` → 查找对应日期 | 下周三预报 |
| "明天去钓鱼天气合适么" | 城市:用户当前位置, 时间:明天, 活动:钓鱼 | `7d` + `indices/type=6` | 天气+钓鱼指数 |
| "后天去旅游天气怎么样" | 城市:用户位置, 时间:后天, 活动:旅游 | `7d` + `indices/type=9` | 天气+旅游指数 |

#### 活动建议查询

当用户询问某项活动是否适合时（如"钓鱼"、"运动"、"旅游"），需要同时调用天气预报和生活指数API：

```python
# 1. 获取天气预报
GET /v7/weather/7d?location=LOCATION_ID

# 2. 获取生活指数 (type参数)
GET /v7/indices/1d?location=LOCATION_ID&type=TYPE
```

生活指数类型：
| type | 活动 | category 说明 |
|------|------|--------------|
| 1 | 洗车 | 适宜/较适宜/不适宜 |
| 2 | 穿衣 | 舒适/较舒适/冷/寒冷 |
| 3 | 感冒 | 易发/较易发/少发 |
| 5 | 紫外线 | 弱/中等/强/很强 |
| 6 | 钓鱼 | 适宜/较适宜/不适宜 |
| 8 | 运动 | 适宜/较适宜/不适宜 |
| 9 | 旅游 | 适宜/较适宜/不适宜 |
| 10 | 舒适度 | 舒适/较舒适/较不舒适 |
| 11 | 晾晒 | 适宜/较适宜/不适宜 |
| 12 | 过敏 | 极易发/易发/较易发/少发 |

## 常用 API

### 1. 城市搜索 (获取 LocationID)

天气 API 需要使用 LocationID，首先通过城市名称获取：

```
GET /geo/v2/city/lookup?location=城市名&range=cn
```

返回的 `location[0].id` 即为 LocationID。

### 2. 实时天气

```
GET /v7/weather/now?location=LOCATION_ID
```

返回字段：`temp`(温度)、`feelsLike`(体感温度)、`text`(天气状况)、`windDir`(风向)、`windScale`(风力)、`humidity`(湿度)、`precip`(降水量)、`pressure`(气压)、`vis`(能见度)

### 3. 每日预报（未来7天预报）

```
GET /v7/weather/7d?location=LOCATION_ID
```

返回未来7天预报，包括日出日落、最高最低温度、天气状况等。

### 4. 每日预报（未来15天预报）

```
GET /v7/weather/15d?location=LOCATION_ID
```

返回未来15天预报，包括日出日落、最高最低温度、天气状况等。

### 5. 逐小时预报（未来24小时预报）

```
GET /v7/weather/24h?location=LOCATION_ID
```

返回未来24小时逐小时预报。

### 6. 空气质量

```
GET /v7/air/now?location=LOCATION_ID
```

### 7. 分钟级降雨（未来15分钟-2小时预报）

```
GET /v7/minutely/15m?location=LOCATION_ID
```

返回未来15分钟-2小时分钟级降雨预报。

### 8. 天气指数

```
GET /v7/indices/1d?location=LOCATION_ID&type=1
```

type: 1=洗车, 2=穿衣, 3=感冒, 5=紫外线, 6=钓鱼, 8=运动, 9=旅游, 10=舒适度, 11=晾晒, 12=过敏

## 调用示例

```bash
# 1. 先搜索城市获取LocationID (key参数放在query中)
curl "https://YOUR_HOST/geo/v2/city/lookup?location=QUERY&range=cn&key=YOUR_KEY"

# 2. 使用LocationID查询实时天气
curl "https://YOUR_HOST/v7/weather/now?location=101010100&key=YOUR_KEY"

# 3. 使用LocationID查询明天的天气
curl "https://YOUR_HOST/v7/weather/7d?location=101010100&key=YOUR_KEY"
```

## 注意事项

- 所有API返回JSON格式数据
- 支持Gzip压缩，添加 `--compressed` 参数可减少流量
- 免费额度：每月5万次请求免费
- 使用完成后请注明数据来源

## API 参考

详细 API 参数和返回字段请参考 [REFERENCES.md](references/api.md)
