# 🍱 Treetive의 점심고민 해결 룰렛

날씨 기반 가중치 시스템과 사용자 맞춤 추천을 적용한 인터랙티브 점심 메뉴 룰렛 웹 애플리케이션입니다.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0-green.svg)

## 🌐 데모

- **로컬 실행**: `http://localhost:8080`
- **Railway 배포**: [배포 후 URL 추가]

---

## ✨ 주요 기능

### 🎯 스마트 추천 시스템
- **사용자 상태 선택**
  - 😊 일반: 날씨 기반 추천
  - 🥗 다이어트 중: 저칼로리 음식 가중치 증가 (×1.8)
  - 🍲 숙취 해소 필요: 국물 요리 가중치 대폭 증가 (×2.0)

### ☀️ 실시간 날씨 기반 가중치
- **추운 날씨 (10도 이하)**: 국물요리 가중치 × 1.5
- **더운 날씨 (28도 이상)**: 시원한 음식 가중치 × 1.5
- **비오는 날**:
  - 200m 이내 식당 가중치 × 1.3
  - 전/부침개 식당 가중치 × 1.2
- **거리 기반**: 200m 이내 가중치 증가, 400m 이상 감소
- **히스토리 기반**: 최근 방문 식당 가중치 감소

### 🎰 개선된 룰렛 애니메이션
- 5초 동안 부드러운 회전
- 빠르게 시작해서 서서히 느려지는 자연스러운 감속
- Quartic ease-out 커브 적용
- 60fps 부드러운 애니메이션

### 📍 카카오 로컬 API 연동
- 회사 위치(서울 강남구 선릉로 667) 기준 반경 500m 이내 식당 검색
- 자동 카테고리 분류 (국물요리, 시원한음식, 면요리, 전/부침개)
- 매일 오전 9시 자동 업데이트 (APScheduler)

### 📊 히스토리 & 통계
- 최근 30일 방문 기록 추적
- 삭제 기능 (확인 모달 포함)
- Top 5 식당 통계
- 총 방문 횟수 및 다른 식당 수

### 🎨 사용자 인터페이스
- 포코팡 폰트 적용 (부드러운 한글 폰트)
- 반응형 디자인 (모바일 지원)
- 날씨 기반 안내 메시지
- 인터랙티브 상태 선택 카드

---

## 🚀 빠른 시작

### 로컬 실행

#### 1. 저장소 클론
```bash
git clone https://github.com/[YOUR_USERNAME]/lunch-roulette.git
cd lunch-roulette
```

#### 2. 가상환경 생성 및 활성화
```bash
# Mac/Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

#### 3. 패키지 설치
```bash
pip install -r requirements.txt
```

#### 4. 환경 변수 설정
```bash
# .env.example을 .env로 복사
cp .env.example .env

# .env 파일 편집 (API 키 입력)
nano .env
```

**필수 API 키:**
- **Kakao REST API Key**: [Kakao Developers](https://developers.kakao.com/)에서 발급
- **OpenWeather API Key**: [OpenWeatherMap](https://openweathermap.org/api)에서 발급

#### 5. 애플리케이션 실행
```bash
python app.py
```

브라우저에서 `http://localhost:8080` 접속

---

## 🚂 Railway 배포

### 1단계: GitHub 저장소 생성

1. [GitHub](https://github.com)에 로그인
2. 새 저장소 생성 (public)
3. 로컬 코드 푸시:

```bash
git add .
git commit -m "Initial commit: Treetive 점심 룰렛"
git branch -M main
git remote add origin https://github.com/[YOUR_USERNAME]/lunch-roulette.git
git push -u origin main
```

### 2단계: Railway 배포

1. [Railway](https://railway.app)에 접속
2. "New Project" → "Deploy from GitHub repo" 선택
3. 저장소 선택: `lunch-roulette`
4. 환경 변수 설정:
   - `KAKAO_REST_API_KEY`: 카카오 API 키
   - `OPENWEATHER_API_KEY`: 날씨 API 키
   - `COMPANY_LAT`: 37.517
   - `COMPANY_LON`: 127.040
   - `SEARCH_RADIUS`: 500

5. 자동 배포 시작!

### 3단계: 공개 URL 확인

- Railway 대시보드 → Settings → Generate Domain
- 생성된 URL로 접속 (예: `https://lunch-roulette-production.up.railway.app`)

---

## 📁 프로젝트 구조

```
lunch-roulette/
├── app.py                  # Flask 백엔드 메인 파일
├── requirements.txt        # Python 패키지 목록
├── Procfile               # Railway 실행 명령
├── runtime.txt            # Python 버전
├── .env.example           # 환경 변수 템플릿
├── .env                   # 환경 변수 (git ignore)
├── .gitignore
├── README.md
├── SETUP.md              # 추가 설정 가이드
├── data/                  # 데이터 저장 폴더
│   ├── restaurants.json   # 식당 정보 (자동 생성)
│   └── history.json       # 히스토리 (자동 생성)
├── static/
│   ├── css/
│   │   └── style.css      # 스타일시트 (포코팡 폰트 포함)
│   ├── js/
│   │   └── app.js         # 프론트엔드 JavaScript
│   ├── fonts/
│   │   └── (PokopangRegular.ttf)  # 폰트 파일 (선택)
│   └── images/
│       └── logo.png       # Treetive 로고
└── templates/
    └── index.html         # 메인 HTML 템플릿
```

---

## 📡 API 엔드포인트

| 메서드 | 엔드포인트 | 설명 |
|--------|-----------|------|
| `GET` | `/` | 메인 페이지 |
| `GET` | `/api/restaurants` | 식당 목록 조회 |
| `GET` | `/api/weather` | 날씨 정보 및 메시지 조회 |
| `POST` | `/api/spin` | 룰렛 돌리기 (사용자 상태 포함) |
| `GET` | `/api/history` | 히스토리 조회 |
| `POST` | `/api/history/delete` | 히스토리 삭제 |
| `GET` | `/api/stats` | 통계 조회 (Top 5) |
| `POST` | `/api/refresh` | 식당 정보 수동 갱신 |

---

## 🎨 커스터마이징

### 위치 변경
`.env` 파일에서 회사 위치 수정:
```env
COMPANY_ADDRESS=원하는 주소
COMPANY_LAT=위도
COMPANY_LON=경도
SEARCH_RADIUS=검색반경(m)
```

### 폰트 추가
1. 포코팡 폰트 다운로드: [noonnu.cc](https://noonnu.cc/font_page/96)
2. `static/fonts/PokopangRegular.ttf`에 저장
3. 폰트 없이도 정상 작동 (시스템 폰트로 대체)

### 로고 변경
- `static/images/logo.png` 교체 (권장: 240x240px, 투명 배경)

---

## 🛠️ 기술 스택

- **백엔드**: Python 3.8+, Flask 3.0
- **프론트엔드**: HTML5, CSS3, Vanilla JavaScript
- **API**:
  - [Kakao 로컬 API](https://developers.kakao.com/docs/latest/ko/local/dev-guide) - 식당 검색
  - [OpenWeatherMap API](https://openweathermap.org/api) - 날씨 정보
- **스케줄러**: APScheduler
- **데이터 저장**: JSON 파일

---

## 🔧 트러블슈팅

### 식당 정보가 로드되지 않음
1. 카카오 API 키가 올바른지 확인
2. API 키에 "카카오맵" 사용 설정이 활성화되어 있는지 확인
3. 터미널에서 에러 메시지 확인

### 날씨 정보가 표시되지 않음
1. OpenWeatherMap API 키가 올바른지 확인
2. API 키 활성화까지 최대 2시간 소요 가능
3. 무료 플랜 사용 제한(60 calls/minute) 확인

### Railway 배포 오류
1. 환경 변수가 모두 설정되었는지 확인
2. Railway 로그에서 에러 메시지 확인
3. `requirements.txt`의 패키지 버전 확인

---

## 📝 라이선스

MIT License - 자유롭게 사용, 수정, 배포 가능합니다.

---

## 🤝 기여

이슈와 풀 리퀘스트는 언제나 환영합니다!

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 👨‍💻 개발자

Made with ❤️ for Treetive lunch lovers

---

## 📚 참고 링크

- [Kakao Developers - 로컬 API](https://developers.kakao.com/docs/latest/ko/local/dev-guide)
- [OpenWeatherMap API](https://openweathermap.org/api)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Railway Documentation](https://docs.railway.app/)

---

## 🎯 향후 개선 계획

- [ ] 네이버 지도 API 추가 연동
- [ ] 식당 메뉴 정보 표시
- [ ] 사용자 즐겨찾기 기능
- [ ] 그룹 투표 기능
- [ ] PWA (Progressive Web App) 지원
- [ ] 다국어 지원

---

**즐거운 점심 시간 되세요! 🍽️**
