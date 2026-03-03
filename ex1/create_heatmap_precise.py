import pandas as pd
import folium
from folium.plugins import HeatMap
import warnings
warnings.filterwarnings('ignore')

print("=" * 80)
print("繪製台灣避難收容所熱點圖（使用原始精確座標）")
print("=" * 80)

# ===== Step 1: Load original data =====
print("\n[步驟1] 讀取原始 CSV 資料...")
df = pd.read_csv('避難收容處所點位檔案v9.csv', encoding='utf-8')
print(f"  - 載入筆數: {len(df)}")

# ===== Step 2: Filter out invalid coordinates =====n
print("\n[步驟2] 排除無效或缺失座標...")
df['緯度'] = pd.to_numeric(df['緯度'], errors='coerce')
df['經度'] = pd.to_numeric(df['經度'], errors='coerce')
df = df.dropna(subset=['緯度', '經度'])
df = df[(df['緯度'] != 0) & (df['經度'] != 0)]
print(f"  - 保留有效座標筆數: {len(df)}")

# ===== Step 3: Prepare weights =====n
print("\n[步驟3] 處理收容人數權重...")
df['預計收容人數'] = pd.to_numeric(df['預計收容人數'], errors='coerce')
missing = df['預計收容人數'].isna().sum()
if missing > 0:
    df['預計收容人數'].fillna(1, inplace=True)
print(f"  - 缺失值已填補: {missing} 筆")

# ===== Step 4: Build heat data =====n
print("\n[步驟4] 建立熱點資料陣列...")
heat_data = df[['緯度', '經度', '預計收容人數']].values.tolist()
print(f"  - 熱點數據筆數: {len(heat_data)}")

# ===== Step 5: Create the map =====n
print("\n[步驟5] 建立地圖...")
center_lat, center_lon = 23.7, 120.9
m = folium.Map(location=[center_lat, center_lon], zoom_start=8)

# ===== Step 6: Add HeatMap =====n
print("\n[步驟6] 添加熱點圖層...")
HeatMap(heat_data, min_opacity=0.1, radius=15, blur=20,
        gradient={0.2: 'blue', 0.4: 'cyan', 0.6: 'yellow', 0.8: 'orange', 1.0: 'red'}).add_to(m)

# ===== Step 7: Title n legend =====n
print("\n[步驟7] 添加說明...")
title_html = f'''
<div style="position: fixed; top: 10px; left: 50px; width: 350px; background-color: white; border:2px solid grey; z-index:9999; font-size:14px; padding:10px; border-radius:5px;">
  <h4 style="margin:0;">台灣避難收容所熱點圖（精確座標）</h4>
  <p style="margin:5px 0;"><b>說明:</b> 座標使用原始 CSV 中的緯/經度，保留所有小數位。</p>
  <p style="margin:5px 0; font-size:12px;"><b>資料統計:</b></p>
  <p style="margin:2px 0; font-size:12px;">設施數: {len(df)} 處</p>
  <p style="margin:2px 0; font-size:12px;">總收容人數: {int(df['預計收容人數'].sum()):,} 人</p>
</div>
'''
m.get_root().html.add_child(folium.Element(title_html))

# ===== Step 8: Save =====n
output = 'shelter_heatmap_precise.html'
m.save(output)
print(f"\n[步驟8] 地圖已儲存: {output}")

print("\n" + "=" * 80)
print("完成！")
print("=" * 80)
print(f"顯示點數: {len(df)}  總收容人數: {int(df['預計收容人數'].sum()):,}")
print(f"輸出檔案: {output}")
