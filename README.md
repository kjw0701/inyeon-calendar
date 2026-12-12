# 인연력
Python과 Streamlit으로 구현한 연애 명리 웹 앱입니다.

## Streamlit Community Cloud 배포
1. https://share.streamlit.io 에서 GitHub 계정으로 로그인합니다.
2. Create app에서 kjw0701/inyeon-calendar 저장소를 선택합니다.
3. Branch는 main, Main file path는 app.py로 설정합니다.
4. Advanced settings의 Secrets에 아래 형식으로 실제 키를 입력합니다.

```toml
GEMINI_API_KEY = "실제 키를 여기에 입력"
GEMINI_MODEL = "gemini-3.5-flash"
```

5. Deploy를 누릅니다. 비공개 저장소가 목록에 없다면 계정 설정에서 GitHub 비공개 저장소 접근 권한을 연결합니다.

실제 키는 Cloud의 Secrets 또는 로컬 .env에 저장하세요.
.streamlit/secrets.toml과 .env는 Git에서 제외됩니다.

## 로컬 실행
Python 3.11 이상을 사용합니다.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

기존 .env의 GEMINI_API_KEY를 자동으로 읽습니다.
Cloud에서는 st.secrets의 값을 우선 사용합니다.
키 미설정 또는 Gemini 연결 실패 시 상태 문구와 함께 기본 풀이를 제공합니다.

## 구조와 해석 기준
- app.py는 Streamlit 화면과 입력 처리를 담당합니다.
- reading.py는 lunar_python으로 연주·월주·일주를 계산하고 Gemini 해설을 요청합니다.
- public 폴더에는 AI로 생성한 남녀 인물 이미지가 있습니다.
- 출생 시각은 한국 정오를 가정하고 시주는 사용하지 않습니다.
- 현재 일자 이후 일지와 육합을 이루는 첫 절기 월을 탐색합니다.
- 결과는 재미로 즐기는 명리 콘텐츠입니다.

## 제출용 압축
```sh
git archive --format=zip --prefix=inyeon-calendar/ -o ../inyeon-calendar.zip HEAD
```

이 명령은 커밋된 파일을 압축합니다. 실제 키 파일은 제외됩니다.
