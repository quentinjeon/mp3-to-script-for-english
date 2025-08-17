# 🎵 Audio → Script Transcription

영어 학습용 오디오 파일을 정확한 텍스트 스크립트로 변환하는 AI 기반 도구입니다.

## 🎯 주요 기능

- **다양한 오디오 형식 지원**: MP3, WAV, M4A, FLAC, AAC
- **OpenAI Whisper 모델**: 최신 음성 인식 기술로 높은 정확도 제공
- **타임스탬프 지원**: 각 문장의 시작/종료 시간 표시
- **다양한 출력 형식**: TXT, JSON, Markdown
- **웹 인터페이스**: Streamlit 기반의 사용자 친화적 UI
- **실시간 처리**: 업로드 즉시 변환 가능

## 🚀 빠른 시작

### 1. 환경 설정

```bash
# 프로젝트 디렉토리로 이동
cd audio_transcription

# 가상환경 생성 (권장)
py -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate
# Mac/Linux:
# source venv/bin/activate

# 필요한 패키지 설치
py -m pip install -r requirements.txt
```

### 2. 실행

```bash
streamlit run app.py
```

브라우저에서 자동으로 `http://localhost:8501`이 열립니다.

## 📖 사용법

### 기본 사용법
1. 웹 브라우저에서 애플리케이션에 접속
2. 사이드바에서 설정 조정:
   - **Whisper 모델 크기**: 정확도와 속도의 균형 선택
   - **출력 형식**: TXT, JSON, Markdown 중 선택
   - **타임스탬프 포함**: 시간 정보 포함 여부
3. 오디오 파일 업로드 (지원 형식: MP3, WAV, M4A, FLAC, AAC)
4. "스크립트 변환 시작" 버튼 클릭
5. 변환 완료 후 결과 확인 및 다운로드

### 모델 크기별 특징

| 모델 | 크기 | 속도 | 정확도 | 권장 용도 |
|------|------|------|--------|-----------|
| tiny | ~39MB | 매우 빠름 | 기본 | 빠른 테스트 |
| base | ~74MB | 빠름 | 좋음 | **일반 사용 (권장)** |
| small | ~244MB | 보통 | 높음 | 정확도 중시 |
| medium | ~769MB | 느림 | 매우 높음 | 고품질 요구 |
| large | ~1550MB | 매우 느림 | 최고 | 최고 품질 필요 |

### 출력 형식

#### TXT 형식
```
[00:05 - 00:10] Hello, welcome to our English learning course.
[00:10 - 00:15] Today we will practice conversation skills.
```

#### JSON 형식
```json
{
  "text": "Hello, welcome to our English learning course. Today we will practice conversation skills.",
  "segments": [
    {
      "start": 5.0,
      "end": 10.0,
      "text": "Hello, welcome to our English learning course."
    }
  ]
}
```

#### Markdown 형식
```markdown
# Audio Transcription

**생성 시간**: 2024-01-15 14:30:25

## 스크립트

### 구간 1
**시간**: 00:05 - 00:10

Hello, welcome to our English learning course.
```

## 🛠️ 기술 스택

- **Backend**: Python 3.8+
- **AI Model**: OpenAI Whisper
- **Web Framework**: Streamlit
- **Audio Processing**: pydub, ffmpeg
- **Dependencies**: torch, torchaudio, numpy

## 📋 시스템 요구사항

### 최소 요구사항
- Python 3.8 이상
- RAM: 4GB (tiny/base 모델용)
- 저장공간: 2GB

### 권장 요구사항
- Python 3.9 이상
- RAM: 8GB (medium/large 모델용)
- GPU: CUDA 지원 GPU (선택사항, 속도 향상)
- 저장공간: 5GB

## 🔧 설치 문제 해결

### Windows에서 ffmpeg 오류 발생 시
```bash
# Chocolatey로 ffmpeg 설치
choco install ffmpeg

# 또는 conda 사용
conda install ffmpeg
```

### Mac에서 ffmpeg 오류 발생 시
```bash
# Homebrew로 ffmpeg 설치
brew install ffmpeg
```

### GPU 사용 설정 (선택사항)
CUDA가 설치된 시스템에서는 자동으로 GPU를 활용합니다.
```bash
# CUDA 버전 확인
nvcc --version

# PyTorch CUDA 버전 확인
python -c "import torch; print(torch.cuda.is_available())"
```

## 📊 성능 벤치마크

### 정확도 (10분 영어 강의 기준)
- **tiny**: ~85%
- **base**: ~90%
- **small**: ~93%
- **medium**: ~95%
- **large**: ~97%

### 처리 속도 (10분 오디오 기준)
- **tiny**: ~30초
- **base**: ~1분
- **small**: ~2분
- **medium**: ~4분
- **large**: ~8분

*실제 성능은 하드웨어 사양과 오디오 품질에 따라 달라질 수 있습니다.

## 🔍 주요 특징

### ✅ 장점
- **높은 정확도**: OpenAI Whisper 모델 사용
- **다양한 형식 지원**: 주요 오디오 형식 모두 지원
- **타임스탬프**: 학습에 유용한 시간 정보 제공
- **사용자 친화적**: 직관적인 웹 인터페이스
- **로컬 처리**: 인터넷 연결 불필요 (모델 다운로드 후)

### ⚠️ 제한사항
- **영어 최적화**: 영어 음성에 가장 높은 정확도
- **처리 시간**: 긴 오디오는 시간이 오래 걸림
- **리소스 사용**: 큰 모델은 많은 메모리 필요

## 🤝 기여하기

1. 이 저장소를 포크합니다
2. 새로운 기능 브랜치를 생성합니다 (`git checkout -b feature/AmazingFeature`)
3. 변경사항을 커밋합니다 (`git commit -m 'Add some AmazingFeature'`)
4. 브랜치에 푸시합니다 (`git push origin feature/AmazingFeature`)
5. Pull Request를 생성합니다

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 `LICENSE` 파일을 참조하세요.

## 📞 지원

문제가 발생하거나 질문이 있으시면:
- 이슈 트래커에 버그 리포트 또는 기능 요청을 등록해주세요
- 사용법 문의는 토론 섹션을 이용해주세요

## 🚨 문제 해결

### 자주 발생하는 오류

#### 1. "No module named 'whisper'" 오류
```bash
py -m pip install openai-whisper
```

#### 2. "ffmpeg not found" 오류
시스템에 ffmpeg을 설치해야 합니다. 위의 설치 문제 해결 섹션을 참조하세요.

#### 3. 메모리 부족 오류
더 작은 모델 크기를 선택하거나 시스템 메모리를 확인하세요.

#### 4. 느린 처리 속도
- GPU가 있다면 CUDA 설치를 확인하세요
- 더 작은 모델을 사용해보세요
- 오디오 파일 크기를 줄여보세요

---

**Happy Learning! 🎓**
