// 전역 변수
let restaurants = [];
let weather = {};
let isSpinning = false;
let deleteTarget = null;

// DOM 요소
const canvas = document.getElementById('roulette-canvas');
const ctx = canvas.getContext('2d');
const spinButton = document.getElementById('spin-button');
const resultSection = document.getElementById('result-section');
const retryButton = document.getElementById('retry-button');
const deleteModal = document.getElementById('delete-modal');
const modalCancel = document.getElementById('modal-cancel');
const modalConfirm = document.getElementById('modal-confirm');

// 색상 팔레트
const colors = [
    '#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8',
    '#F7DC6F', '#BB8FCE', '#85C1E2', '#F8B739', '#52B788'
];

// 초기화
document.addEventListener('DOMContentLoaded', () => {
    initApp();
    setupEventListeners();
    handleLogoError();
});

async function initApp() {
    await loadRestaurants();
    await loadWeather();
    drawRoulette();
    loadHistory();
    loadStats();
}

function setupEventListeners() {
    // 룰렛 돌리기
    spinButton.addEventListener('click', handleSpin);
    retryButton.addEventListener('click', handleRetry);

    // 탭 전환
    document.querySelectorAll('.tab-button').forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;
            switchTab(tabName);
        });
    });

    // 식당 정보 갱신
    document.getElementById('refresh-button').addEventListener('click', handleRefresh);

    // 모달 이벤트
    modalCancel.addEventListener('click', closeDeleteModal);
    modalConfirm.addEventListener('click', confirmDelete);

    // 모달 외부 클릭시 닫기
    deleteModal.addEventListener('click', (e) => {
        if (e.target === deleteModal) {
            closeDeleteModal();
        }
    });
}

function handleLogoError() {
    const logo = document.getElementById('logo');
    logo.addEventListener('error', () => {
        logo.style.display = 'none';
    });

    // 로고가 로드되면 표시
    logo.addEventListener('load', () => {
        logo.style.display = 'block';
    });
}

// API 호출
async function loadRestaurants() {
    try {
        const response = await fetch('/api/restaurants');
        restaurants = await response.json();
        console.log(`${restaurants.length}개 식당 로드 완료`);
    } catch (error) {
        console.error('식당 정보 로드 실패:', error);
        restaurants = [];
    }
}

async function loadWeather() {
    try {
        const response = await fetch('/api/weather');
        weather = await response.json();
        displayWeather();
    } catch (error) {
        console.error('날씨 정보 로드 실패:', error);
    }
}

function displayWeather() {
    document.getElementById('weather-icon').textContent = getWeatherEmoji(weather.icon);
    document.getElementById('weather-temp').textContent = `${weather.temp}°C`;
    document.getElementById('weather-desc').textContent = weather.description;

    // 날씨 메시지 표시
    if (weather.weather_message) {
        document.getElementById('weather-message-text').textContent = weather.weather_message.message;
    }
}

function getWeatherEmoji(icon) {
    const iconMap = {
        '01d': '☀️', '01n': '🌙',
        '02d': '⛅', '02n': '☁️',
        '03d': '☁️', '03n': '☁️',
        '04d': '☁️', '04n': '☁️',
        '09d': '🌧️', '09n': '🌧️',
        '10d': '🌦️', '10n': '🌧️',
        '11d': '⛈️', '11n': '⛈️',
        '13d': '🌨️', '13n': '🌨️',
        '50d': '🌫️', '50n': '🌫️'
    };
    return iconMap[icon] || '🌤️';
}

// 사용자 상태 가져오기
function getUserState() {
    const selected = document.querySelector('input[name="user-state"]:checked');
    return selected && selected.value !== 'normal' ? selected.value : null;
}

function getUserStateLabel(state) {
    const labels = {
        'diet': '다이어트 중 🥗',
        'hangover': '숙취 해소 필요 🍲',
        'normal': '일반 😊'
    };
    return labels[state] || labels['normal'];
}

// 룰렛 그리기
function drawRoulette(rotation = 0) {
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const radius = 200;

    ctx.clearRect(0, 0, canvas.width, canvas.height);

    if (restaurants.length === 0) {
        // 식당이 없을 때
        ctx.fillStyle = '#e9ecef';
        ctx.beginPath();
        ctx.arc(centerX, centerY, radius, 0, 2 * Math.PI);
        ctx.fill();

        ctx.fillStyle = '#666';
        ctx.font = 'bold 20px sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('식당 정보 로딩 중...', centerX, centerY);
        return;
    }

    const anglePerSlice = (2 * Math.PI) / restaurants.length;

    restaurants.forEach((restaurant, index) => {
        const startAngle = index * anglePerSlice - Math.PI / 2 + rotation;
        const endAngle = startAngle + anglePerSlice;

        // 슬라이스 그리기
        ctx.fillStyle = colors[index % colors.length];
        ctx.beginPath();
        ctx.moveTo(centerX, centerY);
        ctx.arc(centerX, centerY, radius, startAngle, endAngle);
        ctx.closePath();
        ctx.fill();

        // 테두리
        ctx.strokeStyle = 'white';
        ctx.lineWidth = 2;
        ctx.stroke();

        // 텍스트
        ctx.save();
        ctx.translate(centerX, centerY);
        ctx.rotate(startAngle + anglePerSlice / 2);
        ctx.textAlign = 'left';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = 'white';
        ctx.font = 'bold 14px sans-serif';

        const text = restaurant.name;
        const maxLength = 8;
        const displayText = text.length > maxLength ? text.substring(0, maxLength) + '...' : text;

        ctx.fillText(displayText, radius / 2, 0);
        ctx.restore();
    });

    // 중앙 원
    ctx.fillStyle = 'white';
    ctx.beginPath();
    ctx.arc(centerX, centerY, 50, 0, 2 * Math.PI);
    ctx.fill();
}

// 개선된 룰렛 회전 애니메이션 - 빠르게 돌다가 서서히 느려지며 멈춤
function spinRoulette(targetIndex) {
    const duration = 5000; // 5초
    const startTime = Date.now();
    const baseRotation = 360 * 10; // 10바퀴 회전
    const targetAngle = targetIndex * (360 / restaurants.length);
    const totalRotation = baseRotation + targetAngle;

    function animate() {
        const elapsed = Date.now() - startTime;
        const progress = Math.min(elapsed / duration, 1);

        // Quartic ease-out: 빠르게 시작해서 점점 느려지는 자연스러운 감속
        // 1 - (1 - x)^4 공식 사용
        const easeProgress = 1 - Math.pow(1 - progress, 4);

        const currentRotation = totalRotation * easeProgress;
        const radiansRotation = (currentRotation * Math.PI) / 180;

        drawRoulette(radiansRotation);

        if (progress < 1) {
            requestAnimationFrame(animate);
        } else {
            isSpinning = false;
            spinButton.disabled = false;
            spinButton.textContent = '룰렛 돌리기';
        }
    }

    animate();
}

// 룰렛 돌리기 핸들러
async function handleSpin() {
    if (isSpinning || restaurants.length === 0) return;

    isSpinning = true;
    spinButton.disabled = true;
    spinButton.textContent = '돌리는 중...';

    // 옵션 수집
    const preventDuplicates = document.getElementById('prevent-duplicates').checked;
    const maxDistance = parseInt(document.getElementById('max-distance').value);
    const excludedCategories = Array.from(document.querySelectorAll('.category-filter:checked'))
        .map(cb => cb.value);
    const userState = getUserState();

    try {
        const response = await fetch('/api/spin', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                prevent_duplicates: preventDuplicates,
                max_distance: maxDistance,
                excluded_categories: excludedCategories,
                user_state: userState
            })
        });

        if (!response.ok) {
            const error = await response.json();
            alert(error.error || '식당을 선택할 수 없습니다');
            isSpinning = false;
            spinButton.disabled = false;
            spinButton.textContent = '룰렛 돌리기';
            return;
        }

        const data = await response.json();
        const selectedRestaurant = data.restaurant;

        // 선택된 식당의 인덱스 찾기
        const targetIndex = restaurants.findIndex(r => r.id === selectedRestaurant.id);

        // 룰렛 애니메이션
        spinRoulette(targetIndex);

        // 결과 표시 (애니메이션 후)
        setTimeout(() => {
            displayResult(selectedRestaurant, data.weather, data.weather_message, data.user_state);
            loadHistory();
            loadStats();
        }, 5000); // 애니메이션 시간과 일치

    } catch (error) {
        console.error('룰렛 돌리기 실패:', error);
        alert('오류가 발생했습니다. 다시 시도해주세요.');
        isSpinning = false;
        spinButton.disabled = false;
        spinButton.textContent = '룰렛 돌리기';
    }
}

// 결과 표시
function displayResult(restaurant, weatherData, weatherMessage, userState) {
    document.getElementById('result-name').textContent = restaurant.name;
    document.getElementById('result-distance').textContent =
        `📍 ${restaurant.distance}m (도보 ${Math.ceil(restaurant.distance / 60)}분)`;
    document.getElementById('result-address').textContent = restaurant.address;
    document.getElementById('result-phone').textContent =
        restaurant.phone ? `📞 ${restaurant.phone}` : '전화번호 정보 없음';

    // 상태 표시
    let statusText = '';
    if (userState) {
        statusText = getUserStateLabel(userState);
    }
    if (weatherMessage) {
        if (statusText) statusText += ' | ';
        statusText += weatherMessage.emoji + ' ' + weatherMessage.type;
    }

    const resultStatus = document.getElementById('result-status');
    if (statusText) {
        resultStatus.textContent = statusText;
        resultStatus.style.display = 'inline-block';
    } else {
        resultStatus.style.display = 'none';
    }

    // 카테고리
    const categoriesHtml = restaurant.categories
        .map(cat => `<span class="category-tag">${cat}</span>`)
        .join('');
    document.getElementById('result-categories').innerHTML = categoriesHtml;

    // 추천 이유
    const reasonsHtml = restaurant.reasons && restaurant.reasons.length > 0
        ? restaurant.reasons.map(reason => `<div class="reason-item">💡 ${reason}</div>`).join('')
        : '<div class="reason-item">맛있는 식사 되세요!</div>';
    document.getElementById('result-reasons').innerHTML = reasonsHtml;

    // 링크
    document.getElementById('result-map-link').href =
        restaurant.place_url || `https://map.kakao.com/link/map/${restaurant.name},${restaurant.lat},${restaurant.lon}`;

    const callLink = document.getElementById('result-call-link');
    if (restaurant.phone) {
        callLink.href = `tel:${restaurant.phone}`;
        callLink.style.display = 'inline-block';
    } else {
        callLink.style.display = 'none';
    }

    resultSection.style.display = 'block';
    resultSection.scrollIntoView({ behavior: 'smooth' });
}

// 다시 돌리기
function handleRetry() {
    resultSection.style.display = 'none';
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// 히스토리 로드
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const history = await response.json();

        const historyList = document.getElementById('history-list');

        if (history.length === 0) {
            historyList.innerHTML = '<p class="empty-message">아직 방문 기록이 없습니다.</p>';
            return;
        }

        const historyHtml = history.slice(-10).reverse().map(item => {
            const date = new Date(item.timestamp);
            const dateStr = `${date.getMonth() + 1}/${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, '0')}`;
            const weatherEmoji = getWeatherEmoji(item.weather.icon);

            return `
                <div class="history-item">
                    <div class="history-info">
                        <h4>${item.restaurant_name}</h4>
                        <p>${weatherEmoji} ${item.weather.temp}°C - ${item.weather.description}</p>
                    </div>
                    <div class="history-actions">
                        <span class="history-date">${dateStr}</span>
                        <button class="btn btn-delete" onclick="openDeleteModal('${item.timestamp}', '${item.restaurant_name}')">삭제</button>
                    </div>
                </div>
            `;
        }).join('');

        historyList.innerHTML = historyHtml;

    } catch (error) {
        console.error('히스토리 로드 실패:', error);
    }
}

// 삭제 모달 열기
function openDeleteModal(timestamp, restaurantName) {
    deleteTarget = timestamp;
    document.getElementById('delete-modal-text').textContent =
        `"${restaurantName}" 방문 기록을 삭제하시겠습니까?`;
    deleteModal.style.display = 'flex';
}

// 삭제 모달 닫기
function closeDeleteModal() {
    deleteModal.style.display = 'none';
    deleteTarget = null;
}

// 삭제 확인
async function confirmDelete() {
    if (!deleteTarget) return;

    try {
        const response = await fetch('/api/history/delete', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                timestamp: deleteTarget
            })
        });

        if (response.ok) {
            await loadHistory();
            await loadStats();
            closeDeleteModal();
        } else {
            const error = await response.json();
            alert(error.error || '삭제에 실패했습니다');
        }
    } catch (error) {
        console.error('삭제 실패:', error);
        alert('오류가 발생했습니다. 다시 시도해주세요.');
    }
}

// 통계 로드
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const stats = await response.json();

        document.getElementById('total-visits').textContent = stats.total_visits;
        document.getElementById('unique-restaurants').textContent = stats.unique_restaurants;

        const topRestaurants = document.getElementById('top-restaurants');

        if (stats.top_restaurants.length === 0) {
            topRestaurants.innerHTML = '<p class="empty-message">통계 데이터가 없습니다.</p>';
            return;
        }

        const topHtml = stats.top_restaurants.map((restaurant, index) => `
            <div class="top-restaurant-item">
                <div class="top-rank">${index + 1}</div>
                <div class="top-info">
                    <h4>${restaurant.name}</h4>
                    <p>${restaurant.address}</p>
                </div>
                <div class="top-visits">${restaurant.visit_count}회</div>
            </div>
        `).join('');

        topRestaurants.innerHTML = topHtml;

    } catch (error) {
        console.error('통계 로드 실패:', error);
    }
}

// 탭 전환
function switchTab(tabName) {
    // 버튼 활성화
    document.querySelectorAll('.tab-button').forEach(button => {
        button.classList.toggle('active', button.dataset.tab === tabName);
    });

    // 콘텐츠 표시
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(`${tabName}-tab`).classList.add('active');

    // 탭 전환 시 데이터 새로고침
    if (tabName === 'history') {
        loadHistory();
    } else if (tabName === 'stats') {
        loadStats();
    }
}

// 식당 정보 수동 갱신
async function handleRefresh() {
    const button = document.getElementById('refresh-button');
    button.disabled = true;
    button.textContent = '갱신 중...';

    try {
        const response = await fetch('/api/refresh', {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            alert(data.message);
            await loadRestaurants();
            drawRoulette();
            document.getElementById('last-update').textContent = new Date().toLocaleString('ko-KR');
        } else {
            alert(data.message || '갱신에 실패했습니다');
        }

    } catch (error) {
        console.error('갱신 실패:', error);
        alert('오류가 발생했습니다. 다시 시도해주세요.');
    } finally {
        button.disabled = false;
        button.textContent = '수동 갱신';
    }
}
