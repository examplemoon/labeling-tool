# CSV Labeling Tool 🏷️

Python/Tkinter 기반 CSV 라벨링 도구

## 특징

- 📁 CSV 파일 로드/저장 (UTF-8, EUC-KR 자동 감지)
- 🏷️ 탭별 카테고리 분류 (제목/키워드, 인물/촬영, 테마 등)
- 🔄 한글→영어 키워드 자동 변환
- ↩️ Undo/Redo 지원
- ⌨️ 단축키 지원

## 설치

**요구 사항:** Python 3.8+

```bash
# 추가 패키지 설치 필요 없음! (Python 표준 라이브러리만 사용)
```

### macOS
```bash
# tkinter 설치 (필요시)
brew install python-tk

# 실행
python3 labeling_app.py
```

### Windows
```bash
python labeling_app.py
```

### Linux
```bash
# tkinter 설치
sudo apt install python3-tk

# 실행
python3 labeling_app.py
```

## 단축키

| 단축키 | 기능 |
|--------|------|
| `Ctrl+O` | 파일 열기 |
| `Ctrl+S` | 저장 |
| `Ctrl+←/→` | 이전/다음 행 |
| `↑/↓` | 이전/다음 탭 |
| `Ctrl+Z` | 실행 취소 |
| `Ctrl+Shift+Z` | 다시 실행 |

## 파일 구조

```
labeling_tool/
├── labeling_app.py        # 메인 앱
├── add_mapping.py         # 키워드 매핑 추가 툴
├── keyword_mapping.csv    # 한글→영어 매핑
└── SETUP_GUIDE.txt        # 상세 가이드
```

## 스크린샷

*(앱 실행 후 스크린샷 추가)*

## 라이선스

MIT License

