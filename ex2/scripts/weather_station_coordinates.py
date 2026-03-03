import requests
import folium
import json
from haversine import haversine, Unit
import os
from dotenv import load_dotenv
import statistics

# 讀取 .env
load_dotenv()
apiKey = os.getenv('CWA_API_KEY')

# 獲取氣象站資料
def get_weather_stations():
    url = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi/O-A0001-001"
    params = {
        'Authorization': apiKey,
        'format': 'JSON'
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data
    except requests.exceptions.RequestException as e:
        print(f"API 請求失敗: {e}")
        return None

# 分析氣象站座標差異
def analyze_station_coordinates():
    data = get_weather_stations()
    
    if not data:
        return
    
    # 建立地圖，中心點設在台灣
    m = folium.Map(location=[23.8, 121.0], zoom_start=7)
    
    stations = data['cwaopendata']['dataset']['Station']
    
    coordinate_differences = []
    
    for station in stations:
        station_name = station['StationName']
        station_id = station['StationId']
        
        # 從 GeoInfo.Coordinates 陣列中取得兩組座標
        coordinates = station['GeoInfo']['Coordinates']
        
        # 找出 TWD67 和 WGS84 座標
        twd67_coords = None
        wgs84_coords = None
        
        for coord in coordinates:
            if coord['CoordinateName'] == 'TWD67':
                twd67_coords = (float(coord['StationLatitude']), float(coord['StationLongitude']))
            elif coord['CoordinateName'] == 'WGS84':
                wgs84_coords = (float(coord['StationLatitude']), float(coord['StationLongitude']))
        
        if twd67_coords and wgs84_coords:
            # 計算兩組座標的距離差異（以公尺為單位）
            distance_m = haversine(twd67_coords, wgs84_coords, unit=Unit.METERS)
            
            coordinate_differences.append({
                'station_name': station_name,
                'station_id': station_id,
                'twd67_coords': twd67_coords,
                'wgs84_coords': wgs84_coords,
                'distance_m': distance_m
            })
            
            # 在地圖上標記兩個座標點
            # 紅色：TWD67 座標
            folium.Marker(
                twd67_coords, 
                popup=f"{station_name}<br>TWD67<br>Lat: {twd67_coords[0]:.6f}<br>Lon: {twd67_coords[1]:.6f}",
                icon=folium.Icon(color='red', icon='info-sign'),
                tooltip=f"{station_name} (TWD67)"
            ).add_to(m)
            
            # 藍色：WGS84 座標
            folium.Marker(
                wgs84_coords, 
                popup=f"{station_name}<br>WGS84<br>Lat: {wgs84_coords[0]:.6f}<br>Lon: {wgs84_coords[1]:.6f}<br>差距: {distance_m:.2f}m",
                icon=folium.Icon(color='blue', icon='map-marker'),
                tooltip=f"{station_name} (WGS84)"
            ).add_to(m)
            
            # 畫線連接兩點
            folium.PolyLine(
                [twd67_coords, wgs84_coords], 
                color='gray', 
                weight=1, 
                dash_array='3, 3',
                opacity=0.6
            ).add_to(m)
            
            # 在連線中點添加距離標註
            mid_lat = (twd67_coords[0] + wgs84_coords[0]) / 2
            mid_lon = (twd67_coords[1] + wgs84_coords[1]) / 2
            
            folium.Marker(
                [mid_lat, mid_lon],
                popup=f"{station_name}<br>座標差距: {distance_m:.2f} 公尺",
                icon=folium.DivIcon(
                    html=f'<div style="background-color: white; border: 1px solid black; border-radius: 3px; padding: 2px 4px; font-size: 10px; font-weight: bold;">{distance_m:.0f}m</div>',
                    icon_size=(40, 20),
                    icon_anchor=(20, 10)
                ),
                tooltip=f"{station_name} 差距: {distance_m:.2f}m"
            ).add_to(m)
    
    # 儲存地圖
    m.save("weather_station_coordinates_map.html")
    print("地圖已儲存為 weather_station_coordinates_map.html")
    
    # 統計分析
    print(f"\n=== 氣象站座標差異統計 ===")
    print(f"總測站數量: {len(coordinate_differences)}")
    
    distances = [diff['distance_m'] for diff in coordinate_differences]
    avg_distance = sum(distances) / len(distances)
    max_distance = max(distances)
    min_distance = min(distances)
    median_distance = statistics.median(distances)
    std_distance = statistics.stdev(distances)
    
    print(f"平均座標差距: {avg_distance:.2f} 公尺")
    print(f"中位數座標差距: {median_distance:.2f} 公尺")
    print(f"標準差: {std_distance:.2f} 公尺")
    print(f"最大座標差距: {max_distance:.2f} 公尺")
    print(f"最小座標差距: {min_distance:.2f} 公尺")
    
    # 距離分組統計
    distance_groups = {
        '500-800m': 0,
        '800-1200m': 0,
        '1200-1600m': 0,
        '1600-2000m': 0,
        '2000m以上': 0
    }
    
    for distance in distances:
        if distance < 800:
            distance_groups['500-800m'] += 1
        elif distance < 1200:
            distance_groups['800-1200m'] += 1
        elif distance < 1600:
            distance_groups['1200-1600m'] += 1
        elif distance < 2000:
            distance_groups['1600-2000m'] += 1
        else:
            distance_groups['2000m以上'] += 1
    
    print(f"\n=== 距離差異分組統計 ===")
    for group, count in distance_groups.items():
        percentage = (count / len(distances)) * 100
        print(f"{group}: {count} 個測站 ({percentage:.1f}%)")
    
    # 計算各縣市的平均距離差異
    county_stats = {}
    for station in coordinate_differences:
        # 從原始資料中取得縣市資訊
        for original_station in stations:
            if original_station['StationId'] == station['station_id']:
                county = original_station['GeoInfo'].get('CountyName', '未知')
                if county not in county_stats:
                    county_stats[county] = []
                county_stats[county].append(station['distance_m'])
                break
    
    print(f"\n=== 各縣市平均距離差異 ===")
    county_averages = {}
    for county, distances in county_stats.items():
        avg = sum(distances) / len(distances)
        county_averages[county] = avg
        print(f"{county}: {avg:.2f} 公尺 ({len(distances)} 個測站)")
    
    # 找出平均距離差異最大和最小的縣市
    if county_averages:
        max_county = max(county_averages, key=county_averages.get)
        min_county = min(county_averages, key=county_averages.get)
        print(f"\n平均距離差異最大縣市: {max_county} ({county_averages[max_county]:.2f} 公尺)")
        print(f"平均距離差異最小縣市: {min_county} ({county_averages[min_county]:.2f} 公尺)")
    
    # 顯示差距最大的前10個測站
    sorted_by_distance = sorted(coordinate_differences, key=lambda x: x['distance_m'], reverse=True)
    
    print(f"\n=== 座標差距最大的前10個測站 ===")
    for i, station in enumerate(sorted_by_distance[:10], 1):
        print(f"{i}. {station['station_name']} ({station['station_id']})")
        print(f"   TWD67: ({station['twd67_coords'][0]:.6f}, {station['twd67_coords'][1]:.6f})")
        print(f"   WGS84: ({station['wgs84_coords'][0]:.6f}, {station['wgs84_coords'][1]:.6f})")
        print(f"   距離差距: {station['distance_m']:.2f} 公尺")
        print()
    
    # 儲存詳細統計資料
    with open("station_coordinate_analysis.json", "w", encoding="utf-8") as f:
        json.dump({
            'summary': {
                'total_stations': len(coordinate_differences),
                'average_distance_m': avg_distance,
                'median_distance_m': median_distance,
                'std_distance_m': std_distance,
                'max_distance_m': max_distance,
                'min_distance_m': min_distance
            },
            'distance_groups': distance_groups,
            'county_statistics': {
                county: {
                    'average_distance_m': sum(distances) / len(distances),
                    'station_count': len(distances),
                    'distances': distances
                }
                for county, distances in county_stats.items()
            },
            'stations': coordinate_differences
        }, f, ensure_ascii=False, indent=2)
    
    print("詳細分析資料已儲存為 station_coordinate_analysis.json")

if __name__ == "__main__":
    analyze_station_coordinates()
