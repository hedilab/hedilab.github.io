# Photo 메뉴 관리 방법

Photo 메뉴는 학회, 수상, 연구실 행사 및 기타 활동을 기록합니다. News는 기존처럼 공식 연구 성과 및 소식의 텍스트 기록으로 유지합니다.

## 등록하기 (Windows)

1. `docs/assets/images/photo/`에 행사 ID를 이름으로 하는 폴더를 만듭니다. 예를 들어 `2027-02-hcik`입니다.
2. 공개 동의를 받은 사진만 해당 폴더에 넣습니다. 파일명은 소문자 영문/숫자/하이픈/밑줄로 구성하고 `.jpg`, `.jpeg`, `.png`, `.webp` 중 하나를 사용합니다. 긴 변 1600~2000px, 사진당 약 200~500KB를 권장합니다(강제 제한 아님). 원본 촬영 파일의 불필요한 EXIF 및 GPS 메타데이터는 삭제하십시오. 단체사진은 잘리지 않도록 비율을 유지해 표시합니다.
3. `content/photos.json`을 UTF-8로 편집합니다. 처음에는 `[]`입니다. 다음은 **입력 형식 예시이며 실제 행사 정보가 아닙니다**. 날짜, 제목, 위치, 사진명, 대체 텍스트를 실제 정보로 바꿉니다. `id`는 폴더 이름과 일치해야 하고 중복되면 안 됩니다.

```json
[
  {
    "id": "2027-02-hcik",
    "date": "2027-02-04",
    "category": "Conference",
    "title": "HCI Korea 2027",
    "location": "Event venue",
    "description": "Short description of the event.",
    "photos": [
      {"file": "01.jpg", "alt": "Members at the conference venue"},
      {"file": "02.jpg", "alt": "Poster presentation", "caption": "Poster session"}
    ],
    "public": true
  }
]
```

- 행사별 필수 값: `id`, `date`(YYYY-MM-DD), `category`(`Conference`, `Award`, `Lab event`, `Other` 중 하나), `title`, `photos`(1장 이상), `public: true`.
- `location`, `description`, 사진별 `caption`은 선택 사항입니다. 간결한 날짜·제목·사진만으로도 운영할 수 있습니다. 사진별 `alt`는 필수입니다.
- 다음 행사는 기존 배열의 마지막 `}` 뒤에 쉼표를 넣고 새 객체를 추가합니다. 입력 순서와 관계없이 연도별·날짜 내림차순으로 표시됩니다.
- 등록되지 않은 사진, 없는 사진, 중복 ID, 비공개(`public: false`) 기록은 검증 오류가 됩니다. 공개 GitHub 저장소에서는 숨김 플래그가 개인정보 보호 기능이 아닙니다. 원본·비공개 사진은 저장소 밖에 보관하십시오. Windows 탐색기의 `Thumbs.db` 등이 있다면 삭제하십시오.

## 로컬 확인 및 배포

```powershell
cd "C:\HEDI_Lab\website"
$env:HEDI_SITE_MODE = "preview"
$env:HEDI_SITE_URL = "https://hedilab.github.io/"
python build.py
python verify.py
python tests/public_payload_check.py
Start-Process ".\docs\photo.html"
```

각 명령이 성공한 후 사진과 제목을 확인합니다. 이후 변경 사항을 선별하여 커밋합니다.

```powershell
git status --short
git add content/photos.json docs/assets/images/photo docs/photo.html
git diff --cached --stat
git commit -m "Add lab photo event"
git push
```

GitHub Actions에서 build/deploy 성공을 확인하고 `https://hedilab.github.io/photo.html`에서 새로고침합니다. GitHub Actions는 Production 모드의 HTML과 사이트맵을 다시 생성합니다. 로컬 preview 빌드로 바뀐 `robots.txt` 및 기타 HTML은 의도하지 않은 변경인지 확인하고, 필요할 때만 복원하십시오.

## 갤러리 동작

- 연도별 자동 그룹화, 행사 날짜 내림차순 정렬, 행사별 복수 사진.
- 화면 크기에 맞춰 카드 수와 사진 배열이 변합니다. 사진을 클릭하면 새 탭에서 전체 사진을 확인할 수 있습니다.
- 첫 화면에 아직 사진이 없으면 빈 갤러리 안내만 표시됩니다.
- 사진을 삭제할 때는 JSON의 해당 사진 항목과 실제 이미지 파일을 함께 삭제합니다. 마지막 사진을 삭제할 때는 행사 객체도 제거합니다.
- `python tests/photo_check.py`는 임시 복사본에서 예시 행사/사진과 실패 사례를 검증합니다. 실제 사진 또는 행사 데이터는 수정하지 않습니다.
