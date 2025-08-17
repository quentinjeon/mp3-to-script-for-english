import streamlit as st
import whisper
import tempfile
import os
import json
from datetime import datetime
import numpy as np
import shutil
import subprocess

def ensure_ffmpeg(ffmpeg_hint_path=None):
    """
    ffmpeg가 PATH 상에 없으면 에러 메시지를 띄우고,
    사용자가 직접 지정한 ffmpeg 경로가 있으면 PATH에 주입합니다.
    """
    def has_ffmpeg():
        return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None

    if has_ffmpeg():
        return True

    # 사용자가 수동 경로를 넘긴 경우
    if ffmpeg_hint_path:
        ffmpeg_bin = os.path.normpath(ffmpeg_hint_path)
        if os.path.isdir(ffmpeg_bin):
            os.environ["PATH"] = ffmpeg_bin + os.pathsep + os.environ.get("PATH", "")
            if has_ffmpeg():
                st.info(f"ffmpeg 경로 적용: {ffmpeg_bin}")
                return True

    # 일반적인 설치 경로들 확인
    common_paths = [
        r"C:\ffmpeg\bin",
        r"C:\Program Files\FFmpeg\bin",
        r"C:\Program Files (x86)\FFmpeg\bin",
        r"C:\ProgramData\chocolatey\lib\ffmpeg\tools\ffmpeg\bin",
        os.path.expanduser("~\\scoop\\apps\\ffmpeg\\current\\bin"),
        os.path.expanduser("~\\AppData\\Local\\Microsoft\\WinGet\\Packages\\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\\ffmpeg-7.1.1-full_build\\bin"),
    ]
    
    for path in common_paths:
        if os.path.exists(path):
            os.environ["PATH"] = path + os.pathsep + os.environ.get("PATH", "")
            if has_ffmpeg():
                st.info(f"ffmpeg 경로 자동 감지: {path}")
                return True

    st.error(
        "⚠️ ffmpeg이 설치되어 있지 않거나 PATH에 등록되어 있지 않습니다.\n\n"
        "해결 방법:\n"
        "1. 새 터미널을 열고 `ffmpeg -version` 명령어가 동작하는지 확인\n"
        "2. 동작하지 않으면 다음 중 하나로 설치:\n"
        "   - `winget install Gyan.FFmpeg`\n"
        "   - `choco install ffmpeg`\n"
        "   - 수동 설치: https://www.gyan.dev/ffmpeg/builds/\n\n"
        "설치 후 새 터미널에서 애플리케이션을 다시 실행하세요."
    )
    return False

def check_ffmpeg_status():
    """ffmpeg 상태를 확인하고 진단 정보를 표시합니다."""
    st.subheader("🔧 FFmpeg 진단")
    
    # which 명령어로 경로 확인
    ffmpeg_path = shutil.which("ffmpeg")
    ffprobe_path = shutil.which("ffprobe")
    
    col1, col2 = st.columns(2)
    with col1:
        if ffmpeg_path:
            st.success(f"✅ ffmpeg 발견: {ffmpeg_path}")
        else:
            st.error("❌ ffmpeg를 찾을 수 없음")
    
    with col2:
        if ffprobe_path:
            st.success(f"✅ ffprobe 발견: {ffprobe_path}")
        else:
            st.error("❌ ffprobe를 찾을 수 없음")
    
    # ffmpeg 버전 확인
    if ffmpeg_path:
        try:
            result = subprocess.run(
                [ffmpeg_path, "-version"], 
                capture_output=True, 
                text=True, 
                timeout=10
            )
            if result.returncode == 0:
                st.code(result.stdout[:500] + "..." if len(result.stdout) > 500 else result.stdout)
            else:
                st.error(f"ffmpeg 실행 오류: {result.stderr}")
        except Exception as e:
            st.error(f"ffmpeg 실행 실패: {e}")

def load_whisper_model(model_size="base"):
    """Whisper 모델을 로드합니다."""
    try:
        model = whisper.load_model(model_size)
        return model
    except Exception as e:
        st.error(f"Whisper 모델 로드 중 오류 발생: {str(e)}")
        return None

def save_audio_file(audio_file):
    """오디오 파일을 임시 파일로 저장합니다."""
    try:
        # 파일 확장자 추출
        file_extension = audio_file.name.split('.')[-1].lower()
        
        # 지원되는 확장자인지 확인
        supported_formats = ['mp3', 'wav', 'm4a', 'flac', 'aac', 'ogg']
        if file_extension not in supported_formats:
            st.error(f"지원되지 않는 파일 형식입니다: {file_extension}")
            return None
        
        # 현재 작업 디렉토리에 temp 폴더 생성 (8.3 경로 문제 회피)
        current_dir = os.getcwd()
        temp_dir = os.path.join(current_dir, "temp_audio")
        
        # temp 디렉토리가 없으면 생성
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
        
        # 파일명 생성 (한글/특수문자 제거, 영문/숫자만)
        import random
        import string
        random_name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=12))
        temp_filename = f"audio_{random_name}.{file_extension}"
        temp_path = os.path.join(temp_dir, temp_filename)
        
        # 파일 내용을 임시 파일에 저장
        with open(temp_path, 'wb') as f:
            f.write(audio_file.getvalue())
        
        # 파일이 정상적으로 생성되었는지 확인
        if os.path.exists(temp_path) and os.path.getsize(temp_path) > 0:
            # 정규화된 절대경로로 반환
            normalized_path = os.path.normpath(os.path.abspath(temp_path))
            return normalized_path
        else:
            st.error("파일 저장에 실패했습니다.")
            return None
            
    except Exception as e:
        st.error(f"파일 저장 중 오류 발생: {str(e)}")
        return None

def transcribe_audio(model, audio_path, include_timestamps=False):
    """Whisper 모델을 사용하여 오디오를 텍스트로 변환합니다."""
    try:
        normalized_path = os.path.normpath(os.path.abspath(audio_path))
        
        if not os.path.exists(normalized_path):
            st.error(f"파일이 존재하지 않습니다: {normalized_path}")
            return None
        
        file_size = os.path.getsize(normalized_path)
        st.info(f"📊 파일 크기: {file_size / (1024*1024):.2f} MB")
        st.info(f"🔍 파일 경로: {normalized_path}")

        result = model.transcribe(
            normalized_path,
            language="en",
            fp16=False,
            verbose=False
        )
        
        return result if include_timestamps else {"text": result["text"]}

    except Exception as e:
        st.error(f"❌ 음성 인식 중 오류: {e}")
        return None

def format_output(result, output_format, include_timestamps=False):
    """결과를 지정된 형식으로 포맷팅합니다."""
    if output_format == "TXT":
        if include_timestamps and "segments" in result:
            formatted_text = ""
            for segment in result["segments"]:
                start_time = f"{int(segment['start'] // 60):02d}:{int(segment['start'] % 60):02d}"
                end_time = f"{int(segment['end'] // 60):02d}:{int(segment['end'] % 60):02d}"
                formatted_text += f"[{start_time} - {end_time}] {segment['text'].strip()}\n"
            return formatted_text
        else:
            return result["text"]
    
    elif output_format == "JSON":
        return json.dumps(result, ensure_ascii=False, indent=2)
    
    elif output_format == "Markdown":
        if include_timestamps and "segments" in result:
            markdown_text = "# Audio Transcription\n\n"
            markdown_text += f"**생성 시간**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            markdown_text += "## 스크립트\n\n"
            for i, segment in enumerate(result["segments"], 1):
                start_time = f"{int(segment['start'] // 60):02d}:{int(segment['start'] % 60):02d}"
                end_time = f"{int(segment['end'] // 60):02d}:{int(segment['end'] % 60):02d}"
                markdown_text += f"### 구간 {i}\n"
                markdown_text += f"**시간**: {start_time} - {end_time}\n\n"
                markdown_text += f"{segment['text'].strip()}\n\n"
            return markdown_text
        else:
            markdown_text = "# Audio Transcription\n\n"
            markdown_text += f"**생성 시간**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            markdown_text += "## 스크립트\n\n"
            markdown_text += result["text"]
            return markdown_text

def main():
    st.set_page_config(
        page_title="Audio → Script Transcription",
        page_icon="🎵",
        layout="wide"
    )
    
    st.title("🎵 Audio → Script Transcription")
    st.markdown("영어 학습용 오디오 파일을 정확한 텍스트 스크립트로 변환합니다.")
    
    # ffmpeg 체크
    if not ensure_ffmpeg():
        check_ffmpeg_status()
        st.stop()
    
    # 사이드바 설정
    st.sidebar.header("⚙️ 설정")
    
    # Whisper 모델 선택
    model_size = st.sidebar.selectbox(
        "Whisper 모델 크기",
        ["tiny", "base", "small", "medium", "large"],
        index=1,
        help="큰 모델일수록 정확도가 높지만 처리 시간이 오래 걸립니다."
    )
    
    # 출력 형식 선택
    output_format = st.sidebar.selectbox(
        "출력 형식",
        ["TXT", "JSON", "Markdown"],
        help="변환된 스크립트의 출력 형식을 선택합니다."
    )
    
    # 타임스탬프 포함 여부
    include_timestamps = st.sidebar.checkbox(
        "타임스탬프 포함",
        value=True,
        help="각 문장의 시작/종료 시간을 포함합니다."
    )
    
    # 메인 컨텐츠
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📁 파일 업로드")
        uploaded_file = st.file_uploader(
            "오디오 파일을 선택하세요",
            type=["mp3", "wav", "m4a", "flac", "aac"],
            help="지원 형식: MP3, WAV, M4A, FLAC, AAC"
        )
        
        if uploaded_file is not None:
            st.success(f"파일 업로드 완료: {uploaded_file.name}")
            st.info(f"파일 크기: {uploaded_file.size / (1024*1024):.2f} MB")
            
            # 오디오 플레이어
            st.audio(uploaded_file)
    
    with col2:
        st.header("🔄 변환 실행")
        
        if uploaded_file is not None:
            if st.button("🎯 스크립트 변환 시작", type="primary"):
                with st.spinner("Whisper 모델을 로드하는 중..."):
                    model = load_whisper_model(model_size)
                
                if model is not None:
                    with st.spinner("오디오 파일을 저장하는 중..."):
                        audio_path = save_audio_file(uploaded_file)
                    
                    if audio_path is not None:
                        with st.spinner("음성을 텍스트로 변환하는 중... (시간이 다소 걸릴 수 있습니다)"):
                            result = transcribe_audio(model, audio_path, include_timestamps)
                        
                        # 임시 파일 정리
                        try:
                            if os.path.exists(audio_path):
                                os.unlink(audio_path)
                                # temp_audio 디렉토리가 비어있으면 삭제
                                temp_dir = os.path.dirname(audio_path)
                                if os.path.exists(temp_dir) and not os.listdir(temp_dir):
                                    os.rmdir(temp_dir)
                        except Exception as cleanup_error:
                            st.warning(f"임시 파일 정리 중 오류: {cleanup_error}")
                        
                        if result is not None:
                            st.success("✅ 변환 완료!")
                            
                            # 결과 표시
                            st.header("📝 변환 결과")
                            
                            formatted_result = format_output(result, output_format, include_timestamps)
                            
                            if output_format == "TXT":
                                st.text_area("변환된 스크립트", formatted_result, height=300)
                            elif output_format == "JSON":
                                st.code(formatted_result, language="json")
                            elif output_format == "Markdown":
                                st.markdown(formatted_result)
                            
                            # 다운로드 버튼
                            file_extension = output_format.lower()
                            if file_extension == "txt":
                                mime_type = "text/plain"
                            elif file_extension == "json":
                                mime_type = "application/json"
                            else:  # markdown
                                mime_type = "text/markdown"
                                file_extension = "md"
                            
                            filename = f"transcription_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_extension}"
                            
                            st.download_button(
                                label=f"📥 {output_format} 파일 다운로드",
                                data=formatted_result,
                                file_name=filename,
                                mime=mime_type
                            )
                            
                            # 통계 정보 표시
                            if "segments" in result:
                                st.subheader("📊 변환 통계")
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("총 구간 수", len(result["segments"]))
                                with col2:
                                    total_duration = result["segments"][-1]["end"] if result["segments"] else 0
                                    st.metric("총 길이", f"{int(total_duration // 60)}분 {int(total_duration % 60)}초")
                                with col3:
                                    word_count = len(result["text"].split())
                                    st.metric("단어 수", word_count)
        else:
            st.info("👆 오디오 파일을 업로드해주세요.")
    
    # 사용법 안내
    with st.expander("📖 사용법 안내"):
        st.markdown("""
        ### 🎯 주요 기능
        - **다양한 오디오 형식 지원**: MP3, WAV, M4A, FLAC, AAC
        - **Whisper AI 모델**: OpenAI의 최신 음성 인식 기술
        - **타임스탬프 지원**: 각 문장의 시작/종료 시간 표시
        - **다양한 출력 형식**: TXT, JSON, Markdown
        
        ### 📝 사용 방법
        1. 왼쪽 사이드바에서 설정을 조정합니다
        2. 오디오 파일을 업로드합니다
        3. "스크립트 변환 시작" 버튼을 클릭합니다
        4. 변환이 완료되면 결과를 확인하고 다운로드합니다
        
        ### ⚙️ 모델 크기별 특징
        - **tiny**: 가장 빠름, 기본적인 정확도
        - **base**: 균형잡힌 속도와 정확도 (권장)
        - **small**: 좋은 정확도, 적당한 속도
        - **medium**: 높은 정확도, 느린 속도
        - **large**: 최고 정확도, 가장 느림
        
        ### 💡 팁
        - 배경 소음이 적은 오디오일수록 정확도가 높습니다
        - 명확한 발음의 영어 음성에 최적화되어 있습니다
        - 긴 오디오의 경우 처리 시간이 오래 걸릴 수 있습니다
        """)

if __name__ == "__main__":
    main()
