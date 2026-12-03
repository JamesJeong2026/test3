# 도시 날씨 검색 (Flask)

도시 이름을 입력하면 현재 날씨를 보여주는 Flask 웹 앱입니다.

## 실행 방법

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

브라우저에서 http://127.0.0.1:5000 을 엽니다. `http://127.0.0.1:5000/?city=Tokyo`처럼 URL로 바로 검색할 수도 있습니다.

## 구조

- `app.py`: Flask 라우트 (`/`, `/?city=...`)
- `weather.py`: Open-Meteo 지오코딩과 현재 날씨 API 호출, WMO 날씨 코드를 한국어로 변환
- `templates/index.html`: 검색 폼과 결과 화면
- `static/style.css`: 스타일

## 데이터 출처와 라이선스

- 날씨 데이터는 [Open-Meteo](https://open-meteo.com/)에서 가져오며 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 라이선스입니다. 페이지 하단에 출처를 표시합니다.
- Open-Meteo 무료 API는 **비상업적 용도**에만 쓸 수 있습니다. 상업적으로 쓰려면 Open-Meteo 유료 플랜이 필요합니다.
- 의존성 라이선스: Flask (BSD-3-Clause), requests (Apache-2.0)
