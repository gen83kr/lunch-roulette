# 🚂 Railway 배포 완벽 가이드

이 가이드를 따라하면 5분 안에 배포가 완료됩니다!

---

## 📋 사전 준비사항

✅ GitHub 계정 (https://github.com)
✅ Railway 계정 (https://railway.app) - GitHub로 로그인 가능
✅ 카카오 API 키
✅ OpenWeather API 키

---

## 1️⃣ GitHub 저장소 생성 및 업로드

### Step 1: GitHub에서 새 저장소 생성

1. https://github.com/new 접속
2. Repository name: `lunch-roulette` (또는 원하는 이름)
3. **Public** 선택 (Railway 무료 플랜은 public 필요)
4. **Add a README file** 체크 해제 (이미 있음)
5. **Create repository** 클릭

### Step 2: 로컬 코드를 GitHub에 푸시

```bash
# 1. GitHub 저장소 URL 복사 (예: https://github.com/YOUR_USERNAME/lunch-roulette.git)

# 2. 원격 저장소 추가
git remote add origin https://github.com/YOUR_USERNAME/lunch-roulette.git

# 3. 브랜치 이름을 main으로 변경 (이미 완료)
git branch -M main

# 4. 코드 푸시
git push -u origin main
```

**성공 메시지:**
```
Enumerating objects: 18, done.
Counting objects: 100% (18/18), done.
...
To https://github.com/YOUR_USERNAME/lunch-roulette.git
 * [new branch]      main -> main
```

---

## 2️⃣ Railway 배포

### Step 1: Railway 프로젝트 생성

1. https://railway.app 접속
2. **Login** → GitHub 계정으로 로그인
3. **New Project** 클릭
4. **Deploy from GitHub repo** 선택
5. **Configure GitHub App** 클릭 (처음 1회만)
   - Treetive organization 또는 개인 계정 선택
   - `lunch-roulette` 저장소 액세스 허용
6. 저장소 목록에서 `lunch-roulette` 선택

### Step 2: 환경 변수 설정

프로젝트가 생성되면:

1. **Variables** 탭 클릭
2. 다음 환경 변수 추가:

```
KAKAO_REST_API_KEY=여기에_카카오_API_키_입력
OPENWEATHER_API_KEY=여기에_날씨_API_키_입력
COMPANY_LAT=37.517
COMPANY_LON=127.040
COMPANY_ADDRESS=서울특별시 강남구 선릉로 667
SEARCH_RADIUS=500
```

**주의:** API 키는 따옴표 없이 입력!

### Step 3: 공개 도메인 생성

1. **Settings** 탭 클릭
2. **Networking** 섹션에서 **Generate Domain** 클릭
3. 생성된 URL 복사 (예: `https://lunch-roulette-production.up.railway.app`)

### Step 4: 배포 완료!

- **Deployments** 탭에서 배포 상태 확인
- 초록색 ✓ 표시가 나오면 성공!
- 생성된 URL로 접속해서 확인

---

## 3️⃣ 배포 확인

### 접속 테스트
```
https://lunch-roulette-production.up.railway.app
```

### 체크리스트
- [ ] 웹사이트가 정상적으로 로드됨
- [ ] 날씨 정보가 표시됨
- [ ] 룰렛이 정상적으로 돌아감
- [ ] 식당 정보가 표시됨 (설정에서 "수동 갱신" 클릭)

---

## 🔧 문제 해결

### ❌ 배포가 실패하는 경우

**1. 로그 확인:**
- Railway 대시보드 → **Deployments** 탭
- 실패한 배포 클릭 → **View Logs**

**2. 흔한 오류:**

**오류:** `ModuleNotFoundError: No module named 'flask'`
**해결:** `requirements.txt` 파일이 제대로 커밋되었는지 확인

**오류:** `Address already in use`
**해결:** Procfile이 올바른지 확인 (`web: python app.py`)

**오류:** `KAKAO_REST_API_KEY not found`
**해결:** Railway 환경 변수가 제대로 설정되었는지 확인

### ❌ 식당 정보가 안 나오는 경우

1. Railway 대시보드에서 **Logs** 확인
2. "설정" 탭에서 **수동 갱신** 버튼 클릭
3. 카카오 API 키가 올바른지 확인

### ❌ 날씨 정보가 안 나오는 경우

1. OpenWeather API 키 확인
2. API 키 활성화까지 최대 2시간 소요
3. Railway 환경 변수 재확인

---

## 🎯 배포 후 할 일

### 1. README 업데이트
`README.md`의 데모 URL 업데이트:
```markdown
## 🌐 데모

- **Railway 배포**: https://your-actual-url.up.railway.app
```

### 2. GitHub 저장소 설명 추가
- GitHub 저장소 페이지 → **About** 톱니바퀴 아이콘
- **Description**: "날씨 기반 스마트 점심 메뉴 추천 룰렛"
- **Website**: Railway URL 입력
- **Topics**: `flask`, `python`, `roulette`, `weather-api`, `kakao-api`

### 3. 자동 배포 설정 (이미 완료!)
- GitHub에 푸시하면 Railway가 자동으로 재배포
- `git push`만 하면 끝!

---

## 💰 Railway 무료 플랜

- **$5 무료 크레딧** (매월 갱신)
- 소규모 앱에 충분
- 사용량 확인: Railway 대시보드 → **Usage**

---

## 🔄 업데이트 배포

코드 수정 후:

```bash
git add .
git commit -m "업데이트 내용"
git push
```

Railway가 자동으로 재배포합니다! (약 1-2분 소요)

---

## 📞 도움이 필요하신가요?

- Railway 문서: https://docs.railway.app/
- Railway Discord: https://discord.gg/railway
- GitHub Issues: 저장소에서 이슈 생성

---

**배포 완료를 축하합니다! 🎉**
