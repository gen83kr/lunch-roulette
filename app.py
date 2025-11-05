from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import requests
import json
import os
import random
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler

# 환경 변수 로드
load_dotenv()

app = Flask(__name__)

# 환경 변수
KAKAO_API_KEY = os.getenv('KAKAO_REST_API_KEY')
OPENWEATHER_API_KEY = os.getenv('OPENWEATHER_API_KEY')
COMPANY_LAT = float(os.getenv('COMPANY_LAT', 37.5048))
COMPANY_LON = float(os.getenv('COMPANY_LON', 127.0486))
SEARCH_RADIUS = int(os.getenv('SEARCH_RADIUS', 500))

# 데이터 파일 경로
RESTAURANTS_FILE = 'data/restaurants.json'
HISTORY_FILE = 'data/history.json'

# 메뉴 카테고리 키워드
CATEGORY_KEYWORDS = {
    '국물요리': ['국밥', '찌개', '탕', '전골', '수제비', '칼국수', '순대국', '설렁탕', '곰탕', '해장국', '육개장', '콩나물국밥'],
    '시원한음식': ['냉면', '냉국수', '샐러드', '회', '쌈밥', '비빔밥', '물냉면', '물회'],
    '면요리': ['파스타', '우동', '라면', '짬뽕', '짜장면', '소바', '쫄면'],
    '전부침개': ['전문', '부침', '막걸리', '빈대떡', '파전'],
    '다이어트': ['샐러드', '회', '쌈밥', '비빔밥', '샐러드바', '포케', '연어', '닭가슴살', '그릴'],
    '저칼로리': ['샐러드', '회', '쌈밥', '비빔밥', '샐러드바', '포케', '연어', '샤브샤브'],
}


def get_restaurants_from_kakao():
    """카카오 로컬 API로 주변 식당 검색"""
    if not KAKAO_API_KEY:
        print("❌ 카카오 API 키가 설정되지 않았습니다.")
        return []

    headers = {"Authorization": f"KakaoAK {KAKAO_API_KEY}"}
    restaurants = []

    # 다양한 키워드로 검색
    keywords = ['맛집', '한식', '중식', '일식', '양식', '분식', '카페', '고기']

    for keyword in keywords:
        url = "https://dapi.kakao.com/v2/local/search/keyword.json"
        params = {
            'query': keyword,
            'x': COMPANY_LON,
            'y': COMPANY_LAT,
            'radius': SEARCH_RADIUS,
            'category_group_code': 'FD6',  # 음식점 카테고리
            'size': 15
        }

        try:
            response = requests.get(url, headers=headers, params=params, timeout=5)
            if response.status_code == 200:
                data = response.json()
                for place in data.get('documents', []):
                    # 중복 제거
                    if not any(r['id'] == place['id'] for r in restaurants):
                        restaurant = {
                            'id': place['id'],
                            'name': place['place_name'],
                            'address': place.get('road_address_name', place.get('address_name')),
                            'phone': place.get('phone', ''),
                            'category': place.get('category_name', ''),
                            'distance': int(place.get('distance', 0)),
                            'lat': float(place['y']),
                            'lon': float(place['x']),
                            'place_url': place.get('place_url', ''),
                            'categories': classify_restaurant(place)
                        }
                        restaurants.append(restaurant)
            else:
                print(f"⚠️  카카오 API 오류: {response.status_code}")
        except Exception as e:
            print(f"❌ 카카오 API 호출 오류 ({keyword}): {e}")

    print(f"✅ {len(restaurants)}개의 식당을 찾았습니다.")
    return restaurants


def classify_restaurant(place):
    """식당 카테고리 자동 분류"""
    categories = []
    place_info = f"{place['place_name']} {place.get('category_name', '')}".lower()

    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in place_info for keyword in keywords):
            categories.append(category)

    # 기본 카테고리
    if not categories:
        categories.append('일반식당')

    return categories


def get_weather():
    """OpenWeatherMap API로 날씨 정보 가져오기"""
    if not OPENWEATHER_API_KEY:
        print("⚠️  OpenWeather API 키가 설정되지 않았습니다. 기본값 사용")
        return {
            'temp': 20,
            'description': '날씨 정보 없음',
            'rain': False,
            'icon': '01d'
        }

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        'lat': COMPANY_LAT,
        'lon': COMPANY_LON,
        'appid': OPENWEATHER_API_KEY,
        'units': 'metric',
        'lang': 'kr'
    }

    try:
        response = requests.get(url, params=params, timeout=5)
        if response.status_code == 200:
            data = response.json()
            weather = {
                'temp': round(data['main']['temp']),
                'description': data['weather'][0]['description'],
                'rain': any(w['main'] == 'Rain' for w in data['weather']),
                'icon': data['weather'][0]['icon']
            }
            print(f"🌤️  현재 날씨: {weather['temp']}°C, {weather['description']}")
            return weather
        else:
            print(f"⚠️  날씨 API 오류: {response.status_code}")
    except Exception as e:
        print(f"❌ 날씨 API 호출 오류: {e}")

    return {
        'temp': 20,
        'description': '날씨 정보를 가져올 수 없습니다',
        'rain': False,
        'icon': '01d'
    }


def get_weather_message(weather):
    """날씨 기반 거리 안내 메시지 생성"""
    temp = weather['temp']
    rain = weather['rain']

    if rain:
        return {
            'message': '비가 와요! 200m 이내 가까운 곳으로 추천해드릴게요 ☔',
            'emoji': '☔',
            'type': 'rain'
        }
    elif temp >= 28:
        return {
            'message': '너무 더워요! 가까운 곳에서 시원한 음식 어때요? 🥵',
            'emoji': '🥵',
            'type': 'hot'
        }
    elif temp <= 10:
        return {
            'message': '날씨가 추워요! 따뜻한 국물 요리는 어떠세요? 🥶',
            'emoji': '🥶',
            'type': 'cold'
        }
    else:
        return {
            'message': '오늘은 날씨가 좋아요! 500m까지 갈 수 있어요! 🌞',
            'emoji': '🌞',
            'type': 'nice'
        }


def calculate_weights(restaurants, weather, history, user_state=None):
    """날씨, 히스토리, 사용자 상태를 고려한 가중치 계산"""
    weighted_restaurants = []

    # 최근 7일 히스토리
    recent_history = [h for h in history if
                     (datetime.now() - datetime.fromisoformat(h['timestamp'])).days < 7]
    recent_ids = [h['restaurant_id'] for h in recent_history[-5:]]

    for restaurant in restaurants:
        weight = 1.0
        reasons = []

        # 날씨 기반 가중치
        temp = weather['temp']
        distance = restaurant['distance']
        categories = restaurant['categories']
        place_info = f"{restaurant['name']} {restaurant.get('category', '')}".lower()

        # 사용자 상태 기반 가중치 (최우선)
        if user_state == 'hangover':
            # 숙취 해소: 국물 음식 대폭 증가
            if '국물요리' in categories:
                weight *= 2.0
                reasons.append('숙취 해소에 좋은 국물요리 🍲')
        elif user_state == 'diet':
            # 다이어트: 저칼로리 음식 증가, 고칼로리 감소
            if '다이어트' in categories or '저칼로리' in categories or '시원한음식' in categories:
                weight *= 1.8
                reasons.append('다이어트에 좋은 건강한 메뉴 🥗')
            # 고칼로리로 추정되는 음식 감소
            high_calorie_keywords = ['고기', '삼겹살', '치킨', '피자', '햄버거', '중국집', '중식', '튀김']
            if any(keyword in place_info for keyword in high_calorie_keywords):
                weight *= 0.5

        # 추운 날씨 (10도 이하)
        if temp <= 10 and '국물요리' in categories:
            weight *= 1.5
            reasons.append('추운 날씨에 따뜻한 국물요리 ❄️')

        # 더운 날씨 (28도 이상)
        if temp >= 28 and '시원한음식' in categories:
            weight *= 1.5
            reasons.append('더운 날씨에 시원한 음식 ☀️')

        # 비오는 날
        if weather['rain']:
            if distance <= 200:
                weight *= 1.3
                reasons.append('비오는 날 가까운 거리 ☔')
            if '전부침개' in categories:
                weight *= 1.2
                reasons.append('비오는 날 전/부침개 🌧️')

        # 거리 가중치
        if distance <= 200:
            weight *= 1.2
            if not any('가까운 거리' in r for r in reasons):
                reasons.append('가까운 거리 📍')
        elif distance >= 400:
            weight *= 0.8

        # 히스토리 기반 가중치 (최근 방문한 식당은 가중치 감소)
        if restaurant['id'] in recent_ids:
            visit_count = recent_ids.count(restaurant['id'])
            weight *= (0.5 ** visit_count)

        weighted_restaurants.append({
            **restaurant,
            'weight': weight,
            'reasons': reasons
        })

    return weighted_restaurants


def weighted_random_choice(weighted_restaurants):
    """가중치 기반 랜덤 선택"""
    if not weighted_restaurants:
        return None

    total_weight = sum(r['weight'] for r in weighted_restaurants)
    random_value = random.uniform(0, total_weight)

    cumulative = 0
    for restaurant in weighted_restaurants:
        cumulative += restaurant['weight']
        if random_value <= cumulative:
            return restaurant

    return weighted_restaurants[0]


def load_restaurants():
    """저장된 식당 데이터 로드"""
    if os.path.exists(RESTAURANTS_FILE):
        try:
            with open(RESTAURANTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 식당 데이터 로드 오류: {e}")
    return []


def save_restaurants(restaurants):
    """식당 데이터 저장"""
    try:
        os.makedirs('data', exist_ok=True)
        with open(RESTAURANTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(restaurants, f, ensure_ascii=False, indent=2)
        print(f"✅ {len(restaurants)}개 식당 정보 저장 완료")
    except Exception as e:
        print(f"❌ 식당 데이터 저장 오류: {e}")


def load_history():
    """히스토리 로드"""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"❌ 히스토리 로드 오류: {e}")
    return []


def save_history(history):
    """히스토리 저장"""
    try:
        os.makedirs('data', exist_ok=True)
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"❌ 히스토리 저장 오류: {e}")


def update_restaurants_job():
    """식당 정보 업데이트 작업 (매일 오전 9시)"""
    print(f"\n{'='*50}")
    print(f"🔄 식당 정보 업데이트 시작: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")

    restaurants = get_restaurants_from_kakao()
    if restaurants:
        save_restaurants(restaurants)
        print(f"✅ {len(restaurants)}개 식당 정보 업데이트 완료\n")
    else:
        print("❌ 식당 정보를 가져오지 못했습니다\n")


# ==================== Flask Routes ====================

@app.route('/')
def index():
    """메인 페이지"""
    return render_template('index.html')


@app.route('/api/restaurants')
def api_restaurants():
    """식당 목록 API"""
    restaurants = load_restaurants()
    return jsonify(restaurants)


@app.route('/api/weather')
def api_weather():
    """날씨 정보 API"""
    weather = get_weather()
    weather_message = get_weather_message(weather)
    return jsonify({
        **weather,
        'weather_message': weather_message
    })


@app.route('/api/spin', methods=['POST'])
def api_spin():
    """룰렛 돌리기 API"""
    data = request.json or {}
    prevent_duplicates = data.get('prevent_duplicates', False)
    max_distance = data.get('max_distance', SEARCH_RADIUS)
    excluded_categories = data.get('excluded_categories', [])
    user_state = data.get('user_state', None)  # 'diet', 'hangover', None

    # 데이터 로드
    restaurants = load_restaurants()
    weather = get_weather()
    weather_message = get_weather_message(weather)
    history = load_history()

    if not restaurants:
        return jsonify({'error': '식당 정보가 없습니다. 설정에서 식당 정보를 갱신해주세요.'}), 400

    # 필터링
    filtered = [r for r in restaurants if
                r['distance'] <= max_distance and
                not any(cat in excluded_categories for cat in r['categories'])]

    if not filtered:
        return jsonify({'error': '조건에 맞는 식당이 없습니다. 필터 설정을 확인해주세요.'}), 400

    # 가중치 계산 (사용자 상태 포함)
    weighted = calculate_weights(filtered, weather, history, user_state)

    # 선택
    selected = weighted_random_choice(weighted)

    if not selected:
        return jsonify({'error': '식당을 선택할 수 없습니다'}), 400

    # 히스토리에 추가
    history.append({
        'restaurant_id': selected['id'],
        'restaurant_name': selected['name'],
        'timestamp': datetime.now().isoformat(),
        'weather': weather,
        'user_state': user_state
    })
    save_history(history)

    print(f"🎯 선택된 식당: {selected['name']} ({selected['distance']}m)")
    if user_state:
        print(f"   사용자 상태: {user_state}")

    return jsonify({
        'restaurant': selected,
        'weather': weather,
        'weather_message': weather_message,
        'user_state': user_state
    })


@app.route('/api/history')
def api_history():
    """히스토리 API"""
    history = load_history()
    # 최근 30일
    recent = [h for h in history if
             (datetime.now() - datetime.fromisoformat(h['timestamp'])).days < 30]
    return jsonify(recent[::-1])  # 최신순 정렬


@app.route('/api/history/delete', methods=['POST'])
def api_delete_history():
    """히스토리 삭제 API"""
    data = request.json or {}
    timestamp = data.get('timestamp')

    if not timestamp:
        return jsonify({'error': '삭제할 항목의 타임스탬프가 필요합니다'}), 400

    history = load_history()

    # 해당 타임스탬프를 가진 항목 삭제
    original_length = len(history)
    history = [h for h in history if h['timestamp'] != timestamp]

    if len(history) == original_length:
        return jsonify({'error': '삭제할 항목을 찾을 수 없습니다'}), 404

    save_history(history)
    print(f"🗑️  히스토리 항목 삭제: {timestamp}")

    return jsonify({
        'success': True,
        'message': '히스토리가 삭제되었습니다'
    })


@app.route('/api/stats')
def api_stats():
    """통계 API"""
    history = load_history()
    restaurants = load_restaurants()

    # 최근 30일 히스토리
    recent = [h for h in history if
             (datetime.now() - datetime.fromisoformat(h['timestamp'])).days < 30]

    # 식당별 방문 횟수
    visit_counts = {}
    for h in recent:
        rid = h['restaurant_id']
        visit_counts[rid] = visit_counts.get(rid, 0) + 1

    # Top 5
    top_restaurants = []
    for rid, count in sorted(visit_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
        restaurant = next((r for r in restaurants if r['id'] == rid), None)
        if restaurant:
            top_restaurants.append({
                **restaurant,
                'visit_count': count
            })

    return jsonify({
        'total_visits': len(recent),
        'unique_restaurants': len(visit_counts),
        'top_restaurants': top_restaurants
    })


@app.route('/api/refresh', methods=['POST'])
def api_refresh():
    """식당 정보 수동 갱신"""
    print("\n🔄 수동 갱신 요청...")
    restaurants = get_restaurants_from_kakao()
    if restaurants:
        save_restaurants(restaurants)
        return jsonify({
            'success': True,
            'count': len(restaurants),
            'message': f'{len(restaurants)}개 식당 정보가 업데이트되었습니다'
        })
    else:
        return jsonify({
            'success': False,
            'message': '식당 정보를 가져오지 못했습니다. API 키를 확인해주세요.'
        }), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🍱 점심 메뉴 룰렛 서버 시작")
    print("="*60)

    # 스케줄러 설정
    scheduler = BackgroundScheduler()
    # 매일 오전 9시에 식당 정보 업데이트
    scheduler.add_job(update_restaurants_job, 'cron', hour=9, minute=0)
    scheduler.start()
    print("⏰ 스케줄러 시작: 매일 오전 9시에 식당 정보 자동 업데이트")

    # 서버 시작 시 식당 정보가 없으면 바로 가져오기
    if not os.path.exists(RESTAURANTS_FILE):
        print("\n📍 초기 식당 정보를 가져옵니다...")
        update_restaurants_job()
    else:
        restaurants = load_restaurants()
        print(f"✅ 저장된 식당 정보: {len(restaurants)}개")

    print(f"\n🌐 서버 주소: http://localhost:8080")
    print(f"📍 회사 위치: {COMPANY_LAT}, {COMPANY_LON}")
    print(f"🔍 검색 반경: {SEARCH_RADIUS}m")
    print("="*60 + "\n")

    try:
        app.run(debug=True, host='0.0.0.0', port=8080)
    except (KeyboardInterrupt, SystemExit):
        print("\n\n⏹️  서버 종료 중...")
        scheduler.shutdown()
        print("✅ 서버가 정상적으로 종료되었습니다.")
