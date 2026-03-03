import pandas as pd
import folium
from folium.plugins import HeatMap
import warnings
warnings.filterwarnings('ignore')

# color function
def capacity_color(n):
    try:
        n = float(n)
    except Exception:
        return 'gray'
    if n <= 0:
        return 'gray'
    if n < 100:
        return 'green'
    elif n < 500:
        return 'orange'
    else:
        return 'red'

print("=" * 80)
print("繪製熱點圖+依收容人數著色的點位")
print("=" * 80)

# load data
print("讀取原始 CSV...")
df = pd.read_csv('避難收容處所點位檔案v9.csv', encoding='utf-8')
print(f"共有 {len(df)} 筆資料")

# filter valid coords
print("過濾有效座標...")
df['緯度'] = pd.to_numeric(df['緯度'], errors='coerce')
df['經度'] = pd.to_numeric(df['經度'], errors='coerce')
df = df.dropna(subset=['緯度', '經度'])
df = df[(df['緯度'] != 0) & (df['經度'] != 0)]
print(f"有效座標 {len(df)} 筆")

# prepare weight
print("處理收容人數權重...")
df['預計收容人數'] = pd.to_numeric(df['預計收容人數'], errors='coerce')
df['預計收容人數'].fillna(0, inplace=True)

heat_data = df[['緯度', '經度', '預計收容人數']].values.tolist()

# map
center_lat, center_lon = 23.7, 120.9
m = folium.Map(location=[center_lat, center_lon], zoom_start=8)

HeatMap(heat_data, min_opacity=0.1, radius=15, blur=20,
        gradient={0.2: 'blue', 0.4: 'cyan', 0.6: 'yellow', 0.8: 'orange', 1.0: 'red'}).add_to(m)

# add colored circle markers
print("繪製帶色點位...")
for idx, row in df.iterrows():
    cap = row['預計收容人數']
    color = capacity_color(cap)
    tooltip_text = f"{row['避難收容處所名稱']}\n預計收容人數: {cap}\n地址: {row.get('避難收容處所地址','')}\n電話: {row.get('管理人電話','')}"
    folium.CircleMarker(
        location=[row['緯度'], row['經度']],
        radius=3,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.7,
        tooltip=tooltip_text
    ).add_to(m)

# title
m.get_root().html.add_child(folium.Element(
    '<div style="position: fixed; top: 10px; left: 50px; width: 360px; background-color: white; border:2px solid grey; z-index:9999; font-size:14px; padding:10px; border-radius:5px;">'
    '<h4 style="margin:0;">熱點圖 + 人數分級點位</h4>'
    '<p style="margin:5px 0;"><b>點位色階:</b> 綠&lt;100、橙100-499、紅≥500、灰缺值</p>'
    '</div>'
))

# save
output = 'shelter_map_colored.html'
m.save(output)
print(f"地圖已儲存為: {output}")
print("結束")
