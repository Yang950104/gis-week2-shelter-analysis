import requests
import json
import os
from dotenv import load_dotenv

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
        
        # 儲存原始回應以檢查結構
        with open("api_response_debug.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print("API 回應已儲存為 api_response_debug.json")
        print("API 回應結構:")
        print(json.dumps(data, ensure_ascii=False, indent=2)[:1000] + "...")
        
        return data
    except requests.exceptions.RequestException as e:
        print(f"API 請求失敗: {e}")
        return None

if __name__ == "__main__":
    get_weather_stations()
