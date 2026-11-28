# HEDI Lab website v1.0.0 | 운영 매뉴얼

동덕여자대학교 HEDI Lab 영문 정적 웹사이트. 7페이지(Home, Research, Publications, People, Projects, News, Contact), 출판·발표 기록 98건, 연구과제 6건을 유지하며 Lecture는 제외한다. 공식 주소: https://hedilab.github.io/. v0.9.1의 정식 공개 환경은 사용자 실행 결과에서 HTTPS 요청 25건 통과, 메인 페이지의 Lighthouse SEO 100점(루트 주소)을 확인했다. v1.0.0은 아래 유지관리 개정을 반영한 릴리스 후보이며, 원격 배포 및 릴리스 태그 등록 후 확정한다.

## v1.0.0 정식 운영용 개정

- Home 메뉴, 상단 및 하단 로고 링크를 `./`로 통일한다. 루트 canonical과 sitemap은 유지하고 `index.html` 파일을 제거하지 않는다. 로컬 검토에는 HTTP 서버 사용을 권장한다(`python -m http.server 8000 --directory docs`, 브라우저 `http://localhost:8000/`).
- Node.js 20 사용 경고를 줄이기 위해 공식 Pages Actions를 `configure-pages@v6.0.0`, `upload-pages-artifact@v5.0.0`, `deploy-pages@v5.0.1`로 변경한다. 실제 Actions 실행으로 호환성과 경고 해소 여부를 확인한다.
- GitHub Actions 저장소 변수 `HEDI_AUTO_DEPLOY=true`, `HEDI_SITE_MODE=production`을 유지한다. `main` push 후 build/deploy 성공 및 `python tools/verify_live.py https://hedilab.github.io/ --mode production` 통과를 확인한 뒤 v1.0.0 태그와 Release를 생성한다.
- 기존 콘텐츠 및 연구 시각 자료는 변경하지 않았다. 전체 외부 링크, 검색엔진 수록 여부 및 개별 논문의 색인 증명은 별도 관리 대상이다.

## v0.9.1 HEDI Lab 리브랜딩 및 시험 배포 준비

- 정식 명칭 Human Experience & Data Intelligence Laboratory, 약칭 HEDI Lab. 슬로건 Understanding humans. Advancing intelligence. 기존 98개 출판 기록, 학술지 레지스트리, 프로젝트 기록, 정량 Figure 내용 및 기존 BibTeX 키를 보존한다. site/people의 현재 브랜드 문자열만 변경하고 연구 SVG의 브랜드 표기를 갱신한다. 기존 Google Sites 주소는 이전 사이트 링크로 유지한다.
- `HEDI_SITE_MODE=preview`(기본값): 각 페이지에 `noindex,nofollow`; sitemap 미생성. 검색엔진의 색인 요청을 제한하지만 인증/비공개 기능은 아니다. 공개 저장소와 Pages는 누구나 볼 수 있다.
- `HEDI_SITE_MODE=production`: 실제 HTTPS `HEDI_SITE_URL` 필수. `index,follow`, 7페이지 sitemap, canonical/OG/Twitter 이미지 주소 생성. 실제 검색 결과 반영은 검색엔진에 달려 있다. 프로젝트 저장소의 `robots.txt`는 사이트 경로 아래에 있으므로 도메인 루트 규칙을 대신하지 않는다. 페이지의 robots 메타 태그는 계속 적용된다.
- 첫 커밋은 빌드/검증만 한다. Pages의 Source를 GitHub Actions로 설정한 뒤 main의 workflow_dispatch로 수동 시험 배포한다. 이후 저장소 Actions 변수 `HEDI_AUTO_DEPLOY=true`를 설정하면 main 커밋마다 자동 배포된다. `HEDI_SITE_MODE=production` 저장소 변수는 정식 공개 승인 후에만 설정한다. Pages 배포 시 configure-pages가 제공하는 base URL을 사용한다.
- `tests/deployment_check.py`, `tests/public_payload_check.py`, `tests/http_check.py`를 추가했다. HTTPS 실서비스의 응답과 메타데이터는 배포 후 `python tools/verify_live.py <정확한 HTTPS 주소> --mode preview`로 점검한다.
- **이 ZIP은 공개 저장소용 소스만 포함한다.** 기존 내부 감사표/QA/권리 검토 자료와 원본 PDF·검토용 이미지·CSV·개인 자료는 저장소 외부에 따로 보관한다. 문서에서 언급하는 이전 감사표나 검토 보고서는 기존 로컬 패키지의 자료이다. `journal_index.py`가 재생성하는 TSV는 `.gitignore` 대상이다.

## v0.9.1 시각 디자인 개정 (v0.8.5 레이아웃 기반)

- 신규 로고 후보 3종(Experience Bridge, Converging Signals, HEDI Monogram)을 벡터로 제작했다. Experience Bridge를 잠정 적용했다. 최종 공식 로고 승인은 아직 필요하다. 동덕여대 공식 로고를 대체하거나 사용 허가를 받았다는 의미가 아니다.
- 메인 Hero의 연구실 소개와 4대 연구 영역의 개념 그래픽을 개정하고 대표 연구 4편을 첫 화면 바로 다음에 배치했다. 기존 graphical abstract 및 상세 연구 설명은 유지했다. Hero의 아이콘은 연구 개념을 나타낸 그림이며 실제 실험 결과가 아니다.
- 7개 페이지의 색상, 타이포그래피, 카드, 메뉴 및 모바일 UI를 일관되게 수정했다. 브랜드 명칭 및 시각 자산 외에는 기존 학술 콘텐츠와 구성원 정보를 유지한다. 출판·발표 98건, 과제 6건, 뉴스 11건을 보존했다.
- `docs/assets/brand/`: 각 후보의 컬러, 반전, 단색 SVG 심볼, 가로형 로고 SVG/PNG, Hero SVG 및 1200×630 공유 카드 PNG/SVG. `docs/assets/favicon.svg`, `favicon.png`도 추가/개정했다.
- `content/brand.json`의 `active`에서 후보를 선택할 수 있다. `experience-bridge`, `converging-signals`, `hedi-monogram` 중 하나를 선택한다. 로고 변경 시 `pip install cairosvg` (시스템 Cairo 설치 필요할 수 있음) 후 `python brand_assets.py --png` → `python build.py` → `python verify.py`를 실행하고 변경된 이미지와 HTML을 모두 커밋한다. SVG만 재생성할 때는 `python brand_assets.py`를 사용한다. 일반 콘텐츠 빌드에는 외부 패키지가 필요 없다. 전체 색상 조정은 `brand.json`뿐 아니라 `docs/assets/style.css`의 v0.8.5 토큰과 개별 컴포넌트 색상도 함께 수정해야 한다.
- SNS 공유 이미지 파일을 완성했고, 배포 주소가 있을 때만 canonical, og:url, og:image, Twitter 카드 정보를 생성한다. GitHub Actions 빌드에서는 configure-pages의 `base_url`을 사용하도록 설정했다. 브랜치 `/docs` 방식이라면 로컬 빌드 전에 정확한 `HEDI_SITE_URL` 환경 변수를 지정해야 한다. 실제 배포 주소 및 SNS 서비스의 표시 결과는 미검증이다.

## v0.8.4 콘텐츠 정비

- People: 교수 직위·학위·경력·연구 관심사, 대학 교수진 페이지 및 저자 소개 링크를 구성했다. 현재 직위는 2026년 IJHCI 저자 소개와 대조했다. 경력은 이전 홈페이지 기록을 유지한다. 교수 사진은 이전 화면에서 추출한 임시 사진이다. 2027년 졸업 예정자 2명과 졸업생 2명은 구분했다. 개인 이메일, 승인되지 않은 사진 및 현재 진로 정보는 입력하지 않았다. 실제 연구원 명단은 확인 후 추가한다.
- Projects: 과제 6건의 월 단위 기간을 시각화하고 DASOM++의 연구 목표 4개를 대학 선정 공지에 근거해 작성했다. 과제 목표는 완료 실적과 구별한다. 확인된 사사 논문 5개와 주제 관련 논문을 분리하고, 각각 논문/출처 링크를 연결했다. 이전 홈페이지의 과제 기간·직책은 협약서와 최종 대조가 필요하며 과제비는 미공개 상태로 유지한다.
- News: 출판 6건, 게재 확정 2건, 연구과제 선정 1건, 이전 수상 소식 2건으로 총 11건을 정리했다. KBS의 accept 날짜는 미확정이며 별도 영역에 둔다. TRF는 2026-11-06 게재 확정일과 2027 권호를 구분한다. DASOM++ 공지 날짜는 대학 공지의 2025-09-02를 사용했다. 상세 검증 근거는 `CONTENT_REVIEW.md` 참조.
- 98건의 출판 데이터, 33개 학술지 색인 레지스트리, 대표 연구 4편과 연구 SVG, Publications HTML은 기존 v0.8.3과 바이트 단위로 동일하다.

## v0.8.3 학술지 분류

학술지 논문 표시 그룹은 **SCIE/SSCI/AHCI → ESCI/SCOPUS → KCI** 순으로 배타적으로 배정한다. 53편 중 45, 1, 7편이다. AHCI는 A&HCI를 지칭하며, 신규 검증 기록이 추가되면 자동 분류된다. 검증되지 않은 학술지는 KCI에 임의 배정하지 않고 검증 대기 상태로 유지한다. Accepted, Editorials, Book chapters, Conference는 별도 그룹으로 유지한다. 기존 색인 태그, 확인 날짜, 과거 이력은 유지했다. 아래 v0.8.2 검증 내용은 변경 전 색인 자료의 기록이다.

## v0.8.2 색인 검증 (2026-11-27)

33개 학술지를 ISSN 기준으로 정리했다. 출판 학술지 논문 53편의 배타적 현재 학술지 분류는 SCIE/SSCI 45편, ESCI 1편, KCI 7편이다. SCIE/SSCI 45편은 SCIE 단독 25, SSCI 단독 6, 두 색인 동시 등재 14편이다(Scopus 등 다른 색인과는 중복 가능). Editorial 1, Accepted 1, Book chapter 1, Conference 42를 별도로 집계한다. 현재 학술지 색인 태그(중복 허용)는 SCIE 39, SSCI 20, ESCI 1, Scopus 46, KCI 10, KCI Excellent 2이다. 현재 색인 기준이지 논문별 WoS/Scopus 수록 증명은 아니다. TRF의 2027년 권호에는 미래의 등재 상태를 단정하지 않는다.

- `content/journal_index.json`: 학술지별 ISSN, 현재 색인, 확인된 수록 시작연도, 별도로 확인한 연도, 출처 URL, 검증 기준일 및 주의사항. 시작연도는 인용색인의 수록 범위이며 최초 등재 결정일과 다를 수 있다. `null`은 과거 이력 미확인이지 미등재를 의미하지 않는다.
- `journal_index.py`: 현재 학술지 색인 기반의 배타적 분류, 출판연도 근거 구분, 감사표 자동 생성. 개별 accession number 검증은 하지 않는다.
- `JOURNAL_INDEX_REGISTRY.tsv`, `JOURNAL_INDEX_AUDIT.tsv`: 학술지 33개 및 전체 98건의 검수 근거. 두 표는 학술지 색인 검증 자료이며 연구실적 인증서는 아니다.
- 공개 페이지에서는 색인별 필터와 출판연도 근거 필터를 분리했다. 색인 필터는 일반 출판 학술지 논문만 대상으로 하며 Accepted/Editorial/Conference/Chapter는 유형 또는 분류 필터로 찾는다.
- 학술지 등재 변경 시 레지스트리 근거를 수정하고 `python journal_index.py` → `python build.py` → `python verify.py`를 실행한다. 과거 연도 근거가 부족할 경우 `confirmed_years` 또는 시작연도 필드에 근거 없는 값을 입력하지 않는다. `legacy_category`는 이전 기록으로 보존한다.

## v0.8.1 변경 사항

저자가 제공한 Google Scholar CSV 100개 기록을 대조했다. 기존 72건 보존, 신규 학술지 논문 6편·학회 19건·책 챕터 1건을 추가하여 총 98건을 수록한다. CSV 중복 2행과 본인 저자명 미확인 편저 도서 2행은 별도 검토 대상으로 분리했다. 기존 목록에만 있는 논문 1편 및 KBS 게재 확정 논문을 보존한다. 64개 학술지/학회/챕터 DOI, 70개 외부 출처 동일성 확인 기록(저자 확인 KBS 포함), 28개 독립 검증 대기 기록. Scholar CSV에는 DOI가 없으므로 새 DOI는 출판사·학술 데이터베이스 등에서 대조했다. CSV의 전체 100행을 처리했지만 프로필 전체를 빠짐없이 내보냈는지는 확인되지 않았다. `SCHOLAR_RECONCILIATION.md` 및 `BIBLIOGRAPHIC_AUDIT.tsv` 참조. 원본 CSV 및 행별 제외·중복 검토표는 별도 보관한다.

## v0.7 변경 및 공개 제한

- 첨부 논문 4편(IJHCI, TRF, JRCS 정식 출판본과 KBS SSRN 프리프린트)을 기준으로 `ga-ijhci.svg`, `ga-trf.svg`, `ga-jrcs.svg`, `ga-kbs.svg`를 실제 보고 수치로 다시 구성했다. TRF DOI와 정량 결과, JRCS 교신저자, 대표 논문 서지/BibTeX 및 TRF 게재 확정 소식을 반영했다.
- JRCS 본문과 Table 1의 불일치로 기존 빈도 그래프를 제거하고, Figure 2 / Table 2의 문맥별 리뷰와 SOM 결과로 교체했다. `FIGURE_PROVENANCE.md`에서 세부 근거를 확인한다.
- KBS는 저자 확인에 따라 Accepted for Publication으로 표기한다. 첨부 PDF는 SSRN 프리프린트이며 최종 게재 원고와 출판사 DOI/권호는 미확인이다.
- 실제 논문 Figure 7개는 공개 저장소와 분리한 `HCD_Lab_v0.7_original_figure_review.zip`에 보관한다. 압축 해제 후 `index.html`에서 자체 제작 SVG의 PNG 미리보기와 원본 Figure를 대조할 수 있다. 재사용 허용 여부와 정확한 표시 문구가 확인된 Figure만 별도 패키지의 `install_originals.py`로 Research에 추가한다. 검토 ZIP/원문 PDF를 공개 저장소에 업로드하지 않는다.

## 1. 파일 구조

```
.github/workflows/pages.yml  # 자동 빌드·검증·배포
content/
  brand.json                # 로고 후보, 잠정 선택 및 브랜드 팔레트
  site.json                 # 연구실 소개, 연구 분야, 이미지, 뉴스, 연락처
  publications.json         # 논문·학회 및 게재 확정 98건
  journal_index.json        # 학술지별 현재/과거 색인 근거
  people.json               # 교수·연구원·졸업생
  projects.json             # 연구과제 6건
  working_papers.json       # 공개 승인 완료 항목만; 현재 빈 배열
journal_index.py             # 색인 분류 및 감사표 생성
JOURNAL_INDEX_AUDIT.tsv      # 98건 색인별 근거
JOURNAL_INDEX_REGISTRY.tsv   # 33개 학술지 색인 레지스트리
brand_assets.py              # 로고·Hero·공유 카드 생성
make_figures.py              # 연구 SVG 생성 (featured_figures.py 호출)
featured_figures.py          # 대표 논문 4개 graphical abstract 생성
build.py                     # JSON에서 7개 HTML 생성
verify.py                    # 로컬 링크·콘텐츠 검증
BIBLIOGRAPHIC_AUDIT.tsv      # 서지 확인 상태 및 출처
FIGURE_PROVENANCE.md         # 시각자료 출처·재구성 범위
MIGRATION_CHECKLIST.md       # 추가 확보 및 검토 대상
QA_REPORT.md                 # 수행한 테스트 및 제한
browser_test.json            # 렌더링·기능 검사 결과
CONTENT_REVIEW.md            # 구성원·과제·뉴스 근거 및 미확인 사항
tests/content_update_check.py # 임시 복사본에서 구성원/과제/뉴스 등록 테스트
 docs/                      # 실제 공개 대상 정적 사이트
   index.html
   assets/brand/
   assets/images/people/
   assets/images/alumni/
   assets/images/research/
   assets/images/publications/
   assets/images/projects/
   assets/style.css
   assets/site.js
```

## 2. 로컬 확인 및 빌드

압축 해제 후 `docs/index.html`을 브라우저에서 열면 정적 미리보기를 확인할 수 있다. 사진을 추가하거나 JSON을 수정한 뒤 저장소 루트에서 아래를 실행한다. Python 3.10 이상 권장. 필수 외부 패키지 없음.

```powershell
python make_figures.py
python journal_index.py
python build.py
python verify.py
```

논문/색인 변경 시에는 `journal_index.py`, `build.py`, `verify.py`를 모두 실행한다. 일반 콘텐츠 변경에는 `build.py`와 `verify.py`만 실행해도 된다. JSON은 UTF-8로 저장하고 파일명 대소문자를 정확히 맞춘다. `docs/*.html`은 생성물이므로 직접 편집하지 않는다. 디자인은 `docs/assets/style.css`, 인터랙션은 `docs/assets/site.js`, 페이지 구조는 `build.py`에서 수정한다.

## 3. 연구원 및 사진 관리

교수는 `content/people.json`의 `director`, 연구원은 `researchers`, 졸업생은 `alumni`를 수정한다. 현재 교수 사진은 기존 화면에서 추출한 임시 저해상도 사진이다. 공개 승인을 받은 원본을 아래 경로에 저장해 교체한다. 졸업생 사진 4장은 동의 확인 전 공개 저장소 밖에 별도로 보관한다.

| 구성원 | 사진 경로 (저장소 루트 기준) |
|---|---|
| Wonjoon Kim | `docs/assets/images/people/wonjoon-kim.jpg` |
| Yeeun Park | `docs/assets/images/alumni/yeeun-park.jpg` |
| Yunsu Kim | `docs/assets/images/alumni/yunsu-kim.jpg` |
| Jieun Jo | `docs/assets/images/alumni/jieun-jo.jpg` |
| Chae Lim Kim | `docs/assets/images/alumni/chae-lim-kim.jpg` |

사진 권장 크기 600×800px(3:4), JPG 또는 WebP. 다른 파일명이나 확장자를 사용할 때 JSON의 `image`를 함께 수정한다. `image`는 `docs/` 내부 상대 경로(예: `assets/images/people/new-researcher.jpg`)를 입력한다. 없는 경우 이니셜 카드가 자동 표시된다. 이미지 로딩 실패 시도 이니셜 대체가 적용된다. 예시:

```json
{
  "id": "new-researcher",
  "name": "Researcher Name",
  "role": "Undergraduate Researcher",
  "education": "HCI Science Major",
  "interests": ["Human–AI Interaction", "Data Science"],
  "image": "assets/images/people/researcher-name.jpg",
  "email": "",
  "profile_url": "",
  "current_position": "",
  "research_projects": ["dasom-plus-plus"],
  "public": true
}
```

졸업 시 해당 객체를 `researchers`에서 `alumni`로 이동하고 학력·진로 및 공개 동의를 확인한다. `stage: "graduating"`은 졸업 예정자, `stage: "alumni"`는 실제 졸업생 영역이다. 예정인 경우 `graduation_status: "expected"`, `graduation_year: 2027` 등으로 관리하고 학력에도 expected라고 표시한다. 실제 졸업 후 수정한다. `current_position`은 확인된 최신 진로만 입력한다. `research_projects`는 `projects.json`의 ID 배열이다. 교수의 `scopus`, `cv`는 빈 값이면 링크를 표시하지 않으며, CV를 공개할 때에는 공개 가능한 URL을 지정한다. 개인 이메일·원본 사진 등은 공개에 동의한 경우만 포함한다. `public: false`는 생성 HTML에서만 감춘다. 공개 저장소의 JSON, 사진 파일 및 커밋 이력까지 비공개로 바꾸는 기능이 아니므로, 실제 민감 자료나 미공개 인적사항은 저장소 밖에 보관한다.

## 4. 논문 및 연구 시각 자료 관리

`content/publications.json`은 98건(출판 학술지 논문 53, editorial 1, 학회 42, 책 챕터 1, 게재 확정 1)이다. 현재 분류는 `journal_index.json`을 통해 자동 계산한다. 과거 색인 근거는 별도로 관리하며, `legacy_category`는 이전 분류 이력이며 `pre_index_review_category`는 이번 검증 직전 분류를 보존한다. `Bibliographic identity verified`로 시작하는 `verification`은 논문 동일성이 출처와 매칭된 상태로 모든 필드·색인의 검증을 의미하지 않는다. 전체 서지 검증은 `BIBLIOGRAPHIC_AUDIT.tsv`에 기록한다. KBS의 `publication_status`, `preprint_url`, `preprint_doi`는 정식 출판 정보와 별도로 보관하고, 출판 후 `year`, `doi`, `venue`, `category`를 확인하여 변경한다. 기존 `explainable-ai` 연구 영역 ID는 기존 링크 호환을 위해 유지한다.

신규 논문 예시:

```json
{
  "id": "new-paper-2026-01",
  "category": "Index verification pending",
  "journal_id": "",
  "year": 2026,
  "authors": "Kim, W.",
  "title": "Confirmed article title",
  "venue": "Confirmed journal and volume",
  "doi": "",
  "source_url": "",
  "verification": "Independent bibliographic verification pending"
}
```

일반 논문은 검증된 학술지의 `journal_id`를 입력하고 초기 `category`를 `Index verification pending`으로 지정한다(자동 분류). 학술지를 아직 검증하지 못했으면 `journal_id`를 비워 둔다. 별도 유형에는 `Conference`, `Accepted journal articles`, `Editorials`, `Book chapters`를 사용한다. 게재 확정 논문이 출판된 후에는 `category`를 `Index verification pending`으로 변경하고 실제 출판 정보 및 상태를 갱신한다. DOI는 `https://doi.org/`를 제외한 문자열. `publisher_url`, `data`, `code`, `bibtex`, `keywords`, `scope`, `figure`는 선택. `figure`의 구조는 아래와 동일. `key_findings`(문자열 배열)를 추가하면 접근 가능한 펼침형 결과 요약을 생성한다. `bibtex`가 없으면 서지 기반 임시 인용문이 생성되므로 출판사 BibTeX로 교체 권장. 학회 국제/국내 분류는 확인된 경우만 `International`/`Domestic`로 표시.

연구 시각 자료는 `docs/assets/images/research/`에 있으며 `make_figures.py`로 생성된다. `FIGURE_PROVENANCE.md`에서 연구 출처와 도식화 범위를 확인한다. 실제 출판 Figure를 확보했다면 재사용 권리·제3자 저작권·연구참여자 동의를 확인하고 별도 파일명으로 저장한 뒤 `site.json`의 `research` 배열 항목 또는 논문 `figure`에 아래 형식을 지정한다.

```json
{
  "image": "assets/images/research/approved-figure.svg",
  "alt": "Accessible description of the illustration",
  "caption": "Study authors, year, figure number, source and reuse credit",
  "visual_type": "Published research figure",
  "source_url": "https://doi.org/..."
}
```

`make_figures.py`는 지정된 연구 SVG 파일을 재생성하므로 새 이미지 파일명은 다르게 정한다. 승인받은 원본 Figure는 별도 검토 패키지의 installer가 `additional_visuals`와 `reuse_approval`을 등록해 Research 페이지 하단에 표시한다. 정량 요약 SVG는 그대로 유지되므로 Home 및 Publications 디자인은 변하지 않는다. 모바일에서는 축소 SVG의 본문이 작아질 수 있어 Full size 링크로 확대할 수 있다. 시각 자료에는 실제 데이터와 개념도를 구분한다. 학술지 라이선스 및 권리 확인이 없는 원본 Figure를 재게시하지 않는다.

## 5. 연구과제·뉴스·홈페이지 업데이트

`projects.json`의 상태, 기관, 기간, 역할을 실제 협약서 기준으로 확인한다. `start`/`end`는 YYYY-MM 형식의 시작월/종료월, `period`는 표시용 기간이며 함께 수정한다. `status`는 `Current` 또는 `Completed`로 직접 갱신한다. 타임라인은 시작/종료월을 이용해 자동 생성하며 `site.json`의 `content_as_of`는 스냅샷 기준일이다. 실제 진척률을 표현하지 않는다. `objectives`는 연구 계획, `related_publications`는 주제 관련 논문 ID, `funded_publications`는 논문에 명시된 동일 과제번호의 사사 문구를 확인한 ID와 근거 URL의 배열이다. 후자의 형식은 `[{"id":"ssci-3","source":"https://doi.org/10.1080/10447318.2026.2732427"}]`이다. 주제 관련 연구를 사사 실적으로 분류하지 않는다.

`site.json`의 `research_news`에 공개 소식을 등록한다. `date`는 확인된 YYYY-MM-DD 날짜(정확한 날짜 미확인 시 빈 문자열과 `date_label`), `kind`는 `publication`/`acceptance`/`funding` 등, `category`는 표시명, `title`, `text`, `source_url`, `source_label`, `date_basis`는 내용과 출처이다. `publication` 또는 `project`에 해당 ID를 지정하면 페이지와 연결된다. 날짜가 없는 현재 항목은 게재 확정 소식만 유지한다. 날짜가 확인된 소식은 연도별 역순 정렬하고, Home에는 최신 소식 및 날짜 미확인 게재 확정 소식을 표시한다. `news`에는 기존 수상소식을 보존한다. `featured_publications`와 각 연구 분야의 `publications` 및 `projects` 배열은 존재하는 ID로 구성해야 한다. `working_papers.json`에 공개 미승인 원고를 저장하지 않는다.

등록 후 `python build.py`, `python verify.py`를 실행한다. `python tests/content_update_check.py`는 별도 임시 복사본으로 신규 연구원, 이미지/이니셜, 과제, 뉴스, 숨김 항목을 테스트하며 실제 공개 데이터에 시험용 기록을 남기지 않는다.

## 6. GitHub Pages 시험 배포

1. 생성된 빈 Public repository: https://github.com/hedilab/hedilab.github.io. 최초 업로드는 아래 배포 가이드에 따라 수행한다.
2. 이 ZIP만 압축 해제한 폴더를 저장소 루트에 커밋한다. `.github/workflows/pages.yml` 등 숨김 파일을 포함해야 한다. 내부 검토 자료는 이 폴더에 넣지 않는다.
3. Settings → Pages → Build and deployment → Source: GitHub Actions. Organization Pages/Actions 정책과 환경 권한을 확인한다.
4. Actions → Build and deploy HEDI Lab → Run workflow → main → Run workflow. 저장소 변수를 아직 설정하지 않았으면 시험 공개(noindex)로 빌드된다.
5. 성공한 실행의 배포 URL을 확인한다. 실제 주소를 `python tools/verify_live.py https://hedilab.github.io/ --mode preview`에 전달하여 확인한다. 이후 실제 URL에서 모바일, 키보드 조작, DOI, BibTeX 복사 및 이미지 표시를 직접 점검한다.
6. 자동 배포를 원할 경우 Settings → Secrets and variables → Actions → Variables → New repository variable에서 `HEDI_AUTO_DEPLOY=true`를 설정한다. 처음에는 수동 배포를 권장한다.
7. 정식 공개 승인 후 `HEDI_SITE_MODE=production` 변수 설정 및 main 수동 재실행. robots/index, sitemap, canonical, SNS 공유 및 실제 HTTPS 재검사. 이전 Google Sites는 정식 공개 전까지 유지한다.

GitHub Actions와 branch `/docs` 방식은 동시에 사용하지 않는다. branch 방식이 필요하면 `HEDI_SITE_URL`과 `HEDI_SITE_MODE`를 정확히 설정한 후 직접 로컬 빌드하고 `docs/`를 커밋한다.

### Scholar 내보내기 파일 대조 (v0.8.1)

개인 PC에서 `python tools/reconcile_scholar.py /path/to/scholar.csv /path/to/review.tsv`를 실행한다. 이 도구는 자동 공개하지 않는다. 상세 절차와 검증 범위는 `SCHOLAR_RECONCILIATION.md`를 참고한다. 원본 CSV와 대조 결과는 공개 저장소에 커밋하지 않는다.
