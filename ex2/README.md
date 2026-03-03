# GIS Week 2 - Weather Station Coordinate Analysis

## 專案概述
本專案分析中央氣象署 API 提供的氣象站座標資料，比較 TWD67 和 WGS84 兩種座標系統的差異。

## 功能特色
- 🌍 分析 835 個氣象站的座標差異
- 📊 詳細統計分析（平均、中位數、標準差等）
- 🗺️ 互動式地圖視覺化（含距離標註）
- 📍 各縣市座標差異統計
- 🔍 識別極端差異案例

## 專案結構
```
ex2/
├── scripts/
│   ├── weather_station_coordinates.py  # 主要分析程式
│   └── debug_api.py                   # API 測試工具
├── output/                             # 分析結果（已忽略）
├── .env                               # API 金鑰（已忽略）
├── .gitignore                         # Git 忽略規則
└── requirements.txt                   # Python 套件依賴
```

## 安裝與執行

### 1. 安裝依賴
```bash
pip install -r requirements.txt
```

### 2. 設定 API 金鑰
在 `.env` 檔案中設定：
```
CWA_API_KEY=你的中央氣象署API金鑰
```

### 3. 執行分析
```bash
cd scripts
python weather_station_coordinates.py
```

## 主要發現
- **平均座標差距**: 855.04 公尺
- **標準差**: 103.12 公尺
- **最大差距**: 3,682.70 公尺（蘇澳站）
- **99.3% 測站**: 差距在 800-1200 公尺之間

## 輸出檔案
- `weather_station_coordinates_map.html` - 互動式地圖
- `station_coordinate_analysis.json` - 詳細統計資料
- `analysis_report.md` - 完整分析報告

## 技術棧
- Python 3.11+
- Requests - API 請求
- Folium - 地圖視覺化
- Haversine - 距離計算
- Pyproj - 座標轉換

## 資安考量
- ✅ API 金鑰已透過 `.env` 和 `.gitignore` 保護
- ✅ 大型輸出檔案已忽略
- ✅ 敏感資料不會提交到版本控制

## 授權
MIT License
