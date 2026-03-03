import pandas as pd
from datetime import datetime

# Read the CSV file
df = pd.read_csv('避難收容處所點位檔案v9.csv', encoding='utf-8')

# Debug: Print column names and first few rows
print("Columns:", df.columns.tolist())
print("\nFirst few rows:")
print(df.head())

# Define excluded counties (金門、連江、澎湖)
excluded_counties = ['金門縣', '連江縣', '澎湖縣']

# Initialize report
report = []
report.append("# GIS 稽核報告\n")
report.append(f"稽核日期: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
report.append(f"檔案: 避難收容處所點位檔案v9.csv\n\n")

# ===== Issue 1: Rows with 0.0 longitude or latitude =====
invalid_coords = df[(df['經度'] == 0.0) | (df['緯度'] == 0.0)].copy()

report.append("## 1. 無效座標（經度或緯度為 0.0）\n\n")
if len(invalid_coords) == 0:
    report.append("✓ 無無效座標\n\n")
else:
    report.append(f"發現 {len(invalid_coords)} 筆無效座標記錄：\n\n")
    report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 |\n")
    report.append("|------|------|------|------|------|-------|\n")
    for idx, row in invalid_coords.iterrows():
        report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} |\n")
    report.append("\n")

# ===== Issue 2: Anomalous points in Taiwan main island =====
# Filter for Taiwan main island (exclude excluded counties)
taiwan_main = df[~df['縣市及鄉鎮市區'].str.contains('|'.join(excluded_counties), na=False)].copy()

# Define valid ranges for Taiwan main island
# Longitude: 120~122, Latitude: 21.5~25.5
anomalous = taiwan_main[
    (~taiwan_main['經度'].between(120, 122, inclusive='both')) | 
    (~taiwan_main['緯度'].between(21.5, 25.5, inclusive='both'))
].copy()

report.append("## 2. 異常點位（台灣本島，排除金門、連江、澎湖）\n\n")
report.append("驗證範圍: 經度 120~122°、緯度 21.5~25.5°\n\n")

if len(anomalous) == 0:
    report.append("✓ 無異常點位\n\n")
else:
    report.append(f"發現 {len(anomalous)} 筆異常點位記錄：\n\n")
    
    # Categorize anomalies
    lon_anomaly = anomalous[~anomalous['經度'].between(120, 122, inclusive='both')]
    lat_anomaly = anomalous[~anomalous['緯度'].between(21.5, 25.5, inclusive='both')]
    both_anomaly = anomalous[
        (~anomalous['經度'].between(120, 122, inclusive='both')) & 
        (~anomalous['緯度'].between(21.5, 25.5, inclusive='both'))
    ]
    
    if len(both_anomaly) > 0:
        report.append(f"### 2.1 經度和緯度均異常（{len(both_anomaly)} 筆）\n\n")
        report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 | 異常原因 |\n")
        report.append("|------|------|------|------|------|-------|----------|\n")
        for idx, row in both_anomaly.iterrows():
            reason = f"經度{row['經度']}，緯度{row['緯度']}"
            report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} | {reason} |\n")
        report.append("\n")
    
    if len(lon_anomaly) > 0:
        report.append(f"### 2.2 經度異常（{len(lon_anomaly)} 筆）\n\n")
        report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 | 異常原因 |\n")
        report.append("|------|------|------|------|------|-------|----------|\n")
        for idx, row in lon_anomaly.iterrows():
            reason = f"經度{row['經度']}（應在120~122之間）"
            report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} | {reason} |\n")
        report.append("\n")
    
    if len(lat_anomaly) > 0:
        report.append(f"### 2.3 緯度異常（{len(lat_anomaly)} 筆）\n\n")
        report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 | 異常原因 |\n")
        report.append("|------|------|------|------|------|-------|----------|\n")
        for idx, row in lat_anomaly.iterrows():
            reason = f"緯度{row['緯度']}（應在21.5~25.5之間）"
            report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} | {reason} |\n")
        report.append("\n")

# ===== Summary =====
report.append("## 3. 稽核摘要\n\n")
report.append(f"- 總筆數: {len(df)}\n")
report.append(f"- 無效座標（0.0）: {len(invalid_coords)} 筆\n")
report.append(f"- 台灣本島點位: {len(taiwan_main)} 筆\n")
report.append(f"- 異常點位: {len(anomalous)} 筆\n")
report.append(f"- 異常率: {(len(anomalous)/len(taiwan_main)*100):.2f}%\n\n")

# Write report
with open('audit_report.md', 'w', encoding='utf-8') as f:
    f.writelines(report)

print(f"\n\n稽核完成！報告已生成: audit_report.md")
print(f"- 無效座標: {len(invalid_coords)} 筆")
print(f"- 台灣本島異常點位: {len(anomalous)} 筆")
