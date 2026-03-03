import pandas as pd
from datetime import datetime

# Read the CSV file
df = pd.read_csv('避難收容處所點位檔案v9.csv', encoding='utf-8')

print("=" * 90)
print("GIS 資料清理流程（改進版 - 聚合重複座標）")
print("=" * 90)

# Record original stats
original_count = len(df)
print(f"\n[步驟1] 原始資料: {original_count} 筆\n")

# ===== Step 1: Filter out invalid coordinates (0.0) =====
print("[步驟2] 標記無效座標（經度或緯度=0.0）")
invalid_coords_mask = (df['經度'] == 0.0) | (df['緯度'] == 0.0)
invalid_coords_df = df[invalid_coords_mask].copy()
print(f"    - 無效座標筆數: {len(invalid_coords_df)} 筆\n")

# ===== Step 2: Filter for Taiwan main island and check spatial anomalies =====
print("[步驟3] 排除空間座標異常點位")
print("    - 排除縣市: 金門縣、連江縣、澎湖縣")
print("    - 有效經度範圍: 120~122°")
print("    - 有效緯度範圍: 21.5~25.5°\n")

excluded_counties = ['金門縣', '連江縣', '澎湖縣']

# Remove excluded counties
df_taiwan = df[~df['縣市及鄉鎮市區'].str.contains('|'.join(excluded_counties), na=False)].copy()

# Remove anomalous coordinates
anomalous_mask = (
    (~df_taiwan['經度'].between(120, 122, inclusive='both')) | 
    (~df_taiwan['緯度'].between(21.5, 25.5, inclusive='both'))
)
anomalous_coords_df = df_taiwan[anomalous_mask].copy()

# Get valid Taiwan data
df_valid = df_taiwan[~anomalous_mask].copy()

print(f"    - 排除異常座標筆數: {len(anomalous_coords_df)} 筆")
print(f"    - 有效資料筆數: {len(df_valid)} 筆\n")

# ===== Step 3: Combine with excluded counties and anomalous data =====
# For non-Taiwan regions, we still process them but don't filter by coordinates
df_non_taiwan = df[df['縣市及鄉鎮市區'].str.contains('|'.join(excluded_counties), na=False)].copy()
print(f"    - 離島(含金門、連江、澎湖): {len(df_non_taiwan)} 筆\n")

# ===== Step 4: Prepare for deduplication and aggregation =====
# Combine valid Taiwan data with non-Taiwan data (離島保持原樣不做座標過濾)
df_to_process = pd.concat([df_valid, df_non_taiwan], ignore_index=True)

print("[步驟4] 聚合重複座標")
print("    - GroupBy條件: 『經度』與『緯度』\n")

# Identify duplicate coordinates
duplicate_coords = df_to_process.groupby(['經度', '緯度']).size()
duplicate_coords_count = len(duplicate_coords[duplicate_coords > 1])
total_duplicates = duplicate_coords[duplicate_coords > 1].sum()

print(f"    - 重複座標個數: {duplicate_coords_count} 個")
print(f"    - 涉及重複點位: {total_duplicates} 筆\n")

# Define aggregation functions
agg_dict = {}

# String columns to concatenate
string_cols = ['避難收容處所名稱', '縣市及鄉鎮市區', '村里', '避難收容處所地址', 
               '預計收容村里', '適用災害類別', '管理人姓名', '管理人電話', '室內', '室外', '適合避難弱者安置']

# For string columns, join with comma
for col in string_cols:
    if col in df_to_process.columns:
        agg_dict[col] = lambda x: ','.join(x.dropna().astype(str).unique())

# For numeric column, sum
if '預計收容人數' in df_to_process.columns:
    agg_dict['預計收容人數'] = 'sum'

# For 序號, keep the first one
if '序號' in df_to_process.columns:
    agg_dict['序號'] = 'first'

print("[步驟5] 執行聚合操作")
print(f"    - 聚合前筆數: {len(df_to_process)} 筆")

# Perform groupby aggregation
df_cleaned = df_to_process.groupby(['經度', '緯度'], as_index=False).agg(agg_dict)

removed_count = len(df_to_process) - len(df_cleaned)
print(f"    - 移除重複筆數: {removed_count} 筆")
print(f"    - 聚合後筆數: {len(df_cleaned)} 筆\n")

# ===== Step 6: Output cleaned data =====
print("[步驟6] 輸出乾淨資料")
df_cleaned.to_csv('cleaned_shelters.csv', index=False, encoding='utf-8')
print(f"    - 檔案: cleaned_shelters.csv ({len(df_cleaned)} 筆)")
print(f"    - 編碼: UTF-8\n")

# ===== Generate Updated Report =====
report = []
report.append("# GIS 稽核與資料清理報告\n\n")
report.append(f"稽核日期: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
report.append(f"原始檔案: 避難收容處所點位檔案v9.csv\n\n")

# ===== Part 1: Cleaning Procedure Summary =====
report.append("## 1. 資料清理程序\n\n")
report.append("### 1.1 清理步驟與邏輯\n\n")
report.append("#### 步驟1：原始資料\n")
report.append(f"- 原始筆數: **{original_count}** 筆\n\n")

report.append("#### 步驟2：排除無效座標\n")
report.append("- 條件: 經度=0.0 或 緯度=0.0\n")
report.append(f"- 排除筆數: **{len(invalid_coords_df)}** 筆\n\n")

report.append("#### 步驟3：排除空間座標異常\n")
report.append("- 排除縣市: 金門縣、連江縣、澎湖縣（離島保留）\n")
report.append(f"- 離島筆數: **{len(df_non_taiwan)}** 筆\n")
report.append("- 台灣本島有效範圍:\n")
report.append("  - 經度: 120° ~ 122°\n")
report.append("  - 緯度: 21.5° ~ 25.5°\n")
report.append(f"- 排除異常筆數: **{len(anomalous_coords_df)}** 筆\n")
report.append(f"- 台灣本島有效點位: **{len(df_valid)}** 筆\n\n")

report.append("#### 步驟4：聚合重複座標\n")
report.append("- GroupBy條件: 『經度』與『緯度』\n")
report.append(f"- 重複座標個數: **{duplicate_coords_count}** 個\n")
report.append(f"- 涉及重複點位: **{total_duplicates}** 筆\n")
report.append("- 聚合規則:\n")
report.append("  - 數值欄位『預計收容人數』: **加總 (sum)**\n")
report.append("  - 字串欄位: **以逗號串接 (unique values)**\n")
report.append("    - 避難收容處所名稱、縣市及鄉鎮市區、村里、地址、\n")
report.append("    - 預計收容村里、適用災害類別、管理人姓名、電話等\n\n")

report.append("#### 步驟5：最終乾淨資料\n")
report.append(f"- 聚合前筆數: **{len(df_to_process)}** 筆\n")
report.append(f"- 移除重複筆數: **{removed_count}** 筆\n")
report.append(f"- 聚合後筆數: **{len(df_cleaned)}** 筆\n")
report.append(f"- 清理率: **{(removed_count/original_count*100):.2f}%**\n\n")

# ===== Part 2: Invalid Coordinates =====
report.append("## 2. 無效座標（經度或緯度為 0.0）\n\n")
if len(invalid_coords_df) == 0:
    report.append("✓ 無無效座標\n\n")
else:
    report.append(f"排除 {len(invalid_coords_df)} 筆無效座標記錄：\n\n")
    report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 |\n")
    report.append("|------|------|------|------|------|-------|\n")
    for idx, row in invalid_coords_df.iterrows():
        report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} |\n")
    report.append("\n")

# ===== Part 3: Anomalous Points =====
report.append("## 3. 空間座標異常點位（台灣本島）\n\n")
report.append("驗證範圍: 經度 120~122°、緯度 21.5~25.5°\n\n")

if len(anomalous_coords_df) == 0:
    report.append("✓ 無異常座標點位\n\n")
else:
    report.append(f"排除 {len(anomalous_coords_df)} 筆異常點位記錄：\n\n")
    
    # Categorize anomalies
    lon_anomaly = anomalous_coords_df[~anomalous_coords_df['經度'].between(120, 122, inclusive='both')]
    lat_anomaly = anomalous_coords_df[~anomalous_coords_df['緯度'].between(21.5, 25.5, inclusive='both')]
    both_anomaly = anomalous_coords_df[
        (~anomalous_coords_df['經度'].between(120, 122, inclusive='both')) & 
        (~anomalous_coords_df['緯度'].between(21.5, 25.5, inclusive='both'))
    ]
    
    if len(both_anomaly) > 0:
        report.append(f"### 3.1 經度和緯度均異常（{len(both_anomaly)} 筆）\n\n")
        report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 |\n")
        report.append("|------|------|------|------|------|-------|\n")
        for idx, row in both_anomaly.iterrows():
            report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} |\n")
        report.append("\n")
    
    if len(lon_anomaly) > 0:
        report.append(f"### 3.2 經度異常（{len(lon_anomaly)} 筆）\n\n")
        report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 |\n")
        report.append("|------|------|------|------|------|-------|\n")
        for idx, row in lon_anomaly.iterrows():
            report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} |\n")
        report.append("\n")
    
    if len(lat_anomaly) > 0:
        report.append(f"### 3.3 緯度異常（{len(lat_anomaly)} 筆）\n\n")
        report.append("| 序號 | 縣市 | 鄉鎮 | 名稱 | 經度 | 緯度 |\n")
        report.append("|------|------|------|------|------|-------|\n")
        for idx, row in lat_anomaly.iterrows():
            report.append(f"| {row['序號']} | {row['縣市及鄉鎮市區']} | {row['村里']} | {row['避難收容處所名稱']} | {row['經度']} | {row['緯度']} |\n")
        report.append("\n")

# ===== Part 4: Duplicate Coordinates Summary =====
report.append("## 4. 重複座標合併摘要\n\n")
report.append(f"- **重複座標個數**: {duplicate_coords_count} 個\n")
report.append(f"- **涉及重複點位**: {total_duplicates} 筆\n")
report.append(f"- **合併規則**:\n")
report.append(f"  - 數值欄位『預計收容人數』: 加總\n")
report.append(f"  - 字串欄位: 以逗號串接相同座標的值\n\n")

report.append("### 4.1 重複座標實例\n\n")
# Show top 10 duplicate coordinates
report.append("| 經度 | 緯度 | 原筆數 | 合併後 |\n")
report.append("|------|------|--------|--------|\n")
duplicate_groups = df_to_process.groupby(['經度', '緯度']).size()
duplicate_only = duplicate_groups[duplicate_groups > 1].sort_values(ascending=False).head(10)
for (lon, lat), count in duplicate_only.items():
    report.append(f"| {lon} | {lat} | {count} | 1 |\n")
report.append("\n")

# ===== Part 5: Summary =====
report.append("## 5. 最終統計報表\n\n")
report.append(f"| 項目 | 筆數 | 備註 |\n")
report.append(f"|------|------|----------|\n")
report.append(f"| 原始資料 | {original_count} | 原始CSV檔案 |\n")
report.append(f"| 無效座標 | -{len(invalid_coords_df)} | 經度或緯度=0.0 |\n")
report.append(f"| 異常座標 | -{len(anomalous_coords_df)} | 超出台灣範圍 |\n")
report.append(f"| 去重前 | {len(df_to_process)} | 排除無效/異常後 |\n")
report.append(f"| 去重移除 | -{removed_count} | 重複座標合併 |\n")
report.append(f"| **最終乾淨資料** | **{len(df_cleaned)}** | **cleaned_shelters.csv** |\n\n")

report.append("### 5.1 輸出檔案\n\n")
report.append(f"| 檔案名稱 | 筆數 | 描述 |\n")
report.append(f"|---------|------|----------|\n")
report.append(f"| cleaned_shelters.csv | {len(df_cleaned)} | 清理、去重、聚合後的乾淨資料 |\n")
report.append(f"| audit_report.md | - | 本稽核與清理報告 |\n\n")

# Write report
with open('audit_report.md', 'w', encoding='utf-8') as f:
    f.writelines(report)

print("[步驟7] 更新稽核報告: audit_report.md\n")

print("=" * 90)
print("✓ 資料清理完成！")
print("=" * 90)
print(f"\n📊 清理摘要:")
print(f"  - 原始資料: {original_count} 筆")
print(f"  - 無效座標: -{len(invalid_coords_df)} 筆")
print(f"  - 異常座標: -{len(anomalous_coords_df)} 筆")
print(f"  - 重複合併: -{removed_count} 筆")
print(f"  - 最終資料: {len(df_cleaned)} 筆 (清理率: {(removed_count/original_count*100):.2f}%)")
print(f"\n📁 輸出檔案:")
print(f"  ✓ cleaned_shelters.csv - {len(df_cleaned)} 筆")
print(f"  ✓ audit_report.md - 完整報告")
