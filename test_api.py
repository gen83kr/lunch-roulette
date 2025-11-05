#!/usr/bin/env python3
"""
API 키 및 환경 변수 테스트 스크립트
"""
import os
import requests
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

def test_env_variables():
    """환경 변수 로드 테스트"""
    print("=" * 60)
    print("1. 환경 변수 로드 테스트")
    print("=" * 60)

    env_vars = {
        'KAKAO_REST_API_KEY': os.getenv('KAKAO_REST_API_KEY'),
        'OPENWEATHER_API_KEY': os.getenv('OPENWEATHER_API_KEY'),
        'COMPANY_ADDRESS': os.getenv('COMPANY_ADDRESS'),
        'COMPANY_LAT': os.getenv('COMPANY_LAT'),
        'COMPANY_LON': os.getenv('COMPANY_LON'),
        'SEARCH_RADIUS': os.getenv('SEARCH_RADIUS')
    }

    all_loaded = True
    for key, value in env_vars.items():
        status = "✅" if value else "❌"
        display_value = value if key not in ['KAKAO_REST_API_KEY', 'OPENWEATHER_API_KEY'] else f"{value[:8]}..." if value else "None"
        print(f"{status} {key}: {display_value}")
        if not value:
            all_loaded = False

    print()
    return all_loaded


def test_kakao_api():
    """카카오 로컬 API 테스트"""
    print("=" * 60)
    print("2. 카카오 로컬 API 테스트")
    print("=" * 60)

    api_key = os.getenv('KAKAO_REST_API_KEY')
    if not api_key:
        print("❌ 카카오 API 키가 설정되지 않았습니다.")
        return False

    lat = float(os.getenv('COMPANY_LAT', 37.5048))
    lon = float(os.getenv('COMPANY_LON', 127.0486))

    headers = {"Authorization": f"KakaoAK {api_key}"}
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    params = {
        'query': '맛집',
        'x': lon,
        'y': lat,
        'radius': 500,
        'category_group_code': 'FD6',
        'size': 5
    }

    try:
        print(f"📍 검색 위치: 위도 {lat}, 경도 {lon}")
        print(f"🔍 검색 키워드: 맛집 (반경 500m)")
        print("요청 중...")

        response = requests.get(url, headers=headers, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()
            restaurants = data.get('documents', [])
            print(f"✅ 카카오 API 테스트 성공!")
            print(f"📊 검색된 식당 수: {len(restaurants)}개")

            if restaurants:
                print("\n상위 3개 식당:")
                for i, place in enumerate(restaurants[:3], 1):
                    print(f"  {i}. {place['place_name']} ({place.get('distance', 'N/A')}m)")
            return True
        elif response.status_code == 401:
            print("❌ 인증 실패: API 키가 올바르지 않습니다.")
            print(f"   상태 코드: {response.status_code}")
            return False
        else:
            print(f"❌ API 호출 실패: 상태 코드 {response.status_code}")
            print(f"   응답: {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류: {e}")
        return False
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False


def test_weather_api():
    """OpenWeatherMap API 테스트"""
    print("\n" + "=" * 60)
    print("3. OpenWeatherMap API 테스트")
    print("=" * 60)

    api_key = os.getenv('OPENWEATHER_API_KEY')
    if not api_key:
        print("❌ OpenWeatherMap API 키가 설정되지 않았습니다.")
        return False

    lat = float(os.getenv('COMPANY_LAT', 37.5048))
    lon = float(os.getenv('COMPANY_LON', 127.0486))

    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        'lat': lat,
        'lon': lon,
        'appid': api_key,
        'units': 'metric',
        'lang': 'kr'
    }

    try:
        print(f"📍 날씨 조회 위치: 위도 {lat}, 경도 {lon}")
        print("요청 중...")

        response = requests.get(url, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()
            temp = round(data['main']['temp'])
            description = data['weather'][0]['description']

            print(f"✅ OpenWeatherMap API 테스트 성공!")
            print(f"🌡️  현재 기온: {temp}°C")
            print(f"☁️  날씨: {description}")

            # 가중치 힌트
            if temp <= 10:
                print("💡 추운 날씨 → 국물요리 가중치 증가")
            elif temp >= 28:
                print("💡 더운 날씨 → 시원한 음식 가중치 증가")

            if 'rain' in description.lower():
                print("💡 비오는 날 → 가까운 식당 & 전/부침개 가중치 증가")

            return True
        elif response.status_code == 401:
            print("❌ 인증 실패: API 키가 올바르지 않습니다.")
            print("   (새로 발급한 키는 활성화까지 최대 2시간 소요)")
            print(f"   상태 코드: {response.status_code}")
            return False
        else:
            print(f"❌ API 호출 실패: 상태 코드 {response.status_code}")
            print(f"   응답: {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"❌ 네트워크 오류: {e}")
        return False
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False


def main():
    """메인 테스트 함수"""
    print("\n" + "🔧" * 30)
    print("점심 메뉴 룰렛 - API 테스트")
    print("🔧" * 30 + "\n")

    # 환경 변수 테스트
    env_ok = test_env_variables()

    if not env_ok:
        print("\n⚠️  일부 환경 변수가 설정되지 않았습니다.")
        print("   .env 파일을 확인해주세요.")
        return

    # API 테스트
    kakao_ok = test_kakao_api()
    weather_ok = test_weather_api()

    # 결과 요약
    print("\n" + "=" * 60)
    print("테스트 결과 요약")
    print("=" * 60)
    print(f"{'✅' if env_ok else '❌'} 환경 변수 로드")
    print(f"{'✅' if kakao_ok else '❌'} 카카오 로컬 API")
    print(f"{'✅' if weather_ok else '❌'} OpenWeatherMap API")

    if env_ok and kakao_ok and weather_ok:
        print("\n🎉 모든 테스트 통과! 애플리케이션을 실행할 준비가 되었습니다.")
        print("\n다음 명령어로 애플리케이션을 실행하세요:")
        print("   python app.py")
    else:
        print("\n⚠️  일부 테스트가 실패했습니다. 위의 오류 메시지를 확인하세요.")

    print()


if __name__ == "__main__":
    main()
