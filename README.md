# inu.fmrc

인천대학교 퓨처모빌리티연구소 홈페이지 (INU Future Mobility Research Institute).
정적 사이트이며 GitHub Pages로 바로 서비스됩니다. 국문·영문 전환을 지원합니다 (주소 뒤 `?lang=en` / `?lang=ko`).

## 메뉴 구성

| 메뉴 | 파일 |
|---|---|
| 참여 안내 | `join.html` (학생 지원, 기업 협력) |
| 연구 | `research.html` (연구 분야, 적용 분야, 연구 인프라, 산학 협력 역량), `labs.html`, `lab-em/ipcl/eccc/hpp/ecsl.html` |
| 행사 | `events.html` (세미나, 교육 프로그램) |
| 소식 | `news.html` |
| 연구소 소개 | `about.html` (미션, 연구소장 인사말, 연혁), `people.html` (교수진, 연구원), `centers.html`, `contact.html` |

## 내용 수정

### 1. 교수님 입력 시트 (소식, 세미나, 구성원, 교수 정보)

일상적인 업데이트는 공유 Google 스프레드시트에서 합니다. 홈페이지는 방문자가 열 때마다 시트를 읽어
아래 영역을 갱신하며, 시트를 읽지 못하면 페이지에 들어 있는 기존 내용을 그대로 보여 줍니다.

| 시트 탭 | 홈페이지에 반영되는 곳 |
|---|---|
| 소식 | 홈의 소식(최신 5건), 소식 페이지 — **게시** 칸이 TRUE인 행만 |
| 세미나 | 홈·행사 페이지의 예정된 세미나, 지난 세미나 — **게시** 칸이 TRUE인 행만 |
| 구성원 | 연구실 상세 페이지, 교수진 페이지의 연구원 표 |
| 교수정보 | 교수진 페이지, 연구실 상세 페이지, 연락처 표 (이름, 직위, 이메일, 전화, 위치, 웹사이트, 사진, 약력) |

**처음 한 번 설정**
1. `tools/sheet-template.xlsx`를 Google 드라이브에 올리고 Google 스프레드시트로 엽니다
   ([파일 > Google 스프레드시트로 저장]). 현재 홈페이지 내용이 미리 채워져 있습니다.
2. [공유]에서 일반 액세스를 **링크가 있는 모든 사용자 · 뷰어**로 바꿉니다 (홈페이지가 읽을 수 있도록).
3. 교수님들을 **편집자**로 추가합니다.
4. 소식·세미나 탭의 **게시** 열을 선택하고 [데이터 > 시트 및 범위 보호]로 관리자만 수정하도록 설정합니다.
   [삽입 > 체크박스]를 적용하면 체크로 승인할 수 있습니다.
5. 시트 주소의 `/d/`와 `/edit` 사이 문자열(시트 ID)을 `tools/content.py`의 `SHEET_ID`에 넣고
   `python3 tools/build.py`를 실행한 뒤 저장소에 올립니다.
   (또는 `assets/js/site-config.js`의 `"sheetId"` 값을 GitHub 웹에서 직접 고쳐도 됩니다.)

입력 규칙은 시트의 **입력 안내** 탭에 있습니다. 탭 이름과 1행의 열 제목은 바꾸지 마세요.

### 2. 구조와 고정 내용

연구실 추가, 메뉴, 연구 분야, 연구실 상세 설명 같은 고정 내용은 `tools/content.py`를 고친 뒤
아래 명령으로 전체 페이지를 다시 만듭니다 (Python 3 필요). 메뉴·머리글·바닥글은 `tools/build.py`에 있습니다.

```
python3 tools/build.py
```

`content.py`의 `NEWS`, `SEMINARS`, `MEMBERS`는 시트를 연결하지 않았거나 읽지 못할 때 보이는 기본값입니다.
HTML 파일을 직접 고치면 `build.py` 실행 시 덮어쓰이므로 주의하세요.

## 이미지

- 표지(`assets/img/hero.jpg`, `hero-1600.jpg`)는 `tools/cover/cover.py`가 그리는 상징 그림입니다.
  가운데 전동화 표시(엠블럼 가운데 문양)와 전기차·휴머노이드·AMR·드론·인공위성 아이콘을 빛나는 선으로 이었습니다.
  - **그림을 고치려면:** `cover.py` 맨 위의 LAYOUT 부분(아이콘 위치·크기·종류)을 고친 뒤
    `python3 tools/cover/cover.py`를 실행하면 `hero.svg`, `hero.jpg`, `hero-1600.jpg`가 다시 만들어집니다
    (JPG 생성에는 `pip install playwright pillow` 후 `playwright install chromium`이 필요합니다).
  - **다른 그림으로 바꾸려면:** 가로 2400 × 세로 1000 픽셀(비율 12:5) 이미지를 `assets/img/hero.jpg`로,
    1600 × 667 크기를 `hero-1600.jpg`로 덮어쓰고 `python3 tools/build.py`를 실행합니다.
    왼쪽 약 45%는 문구 박스가 덮으므로 주요 대상은 오른쪽에 두세요.
  - 이전 3D 표지의 원본 장면은 `tools/cover/scene-mobility.html`, `scene-motor.html`에 남아 있습니다.
- 나머지 사진·도판은 연구소 소개자료에서 가져온 것입니다. 같은 파일명으로 덮어쓰면 교체됩니다.
  고해상도 원본(특히 교수 사진, 개소식 사진)으로 바꾸면 더 선명해집니다.

## GitHub Pages 켜기

1. 이 폴더의 파일을 모두 저장소 최상위(main 브랜치)에 올립니다.
2. Settings → Pages → Source: **Deploy from a branch**, Branch: **main / (root)** → Save
3. 1~2분 뒤 `https://profkdw.github.io/inu.fmrc/` 에서 확인합니다.

## 학교 도메인 연결

**GitHub에 도메인을 먼저 등록한 뒤** 학교에 DNS 등록을 요청하세요.

1. Settings → Pages → Custom domain 에 학교에서 받을 도메인을 입력하고 Save (`CNAME` 파일이 자동 생성됨).
2. 학교 전산 담당 부서에 아래 중 하나를 요청합니다.
   - (권장) CNAME 레코드: 받은 도메인 → `profkdw.github.io`
   - IP만 받는 경우 A 레코드 4개: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
3. DNS 반영(최대 24시간) 후 Settings → Pages 에서 **Enforce HTTPS** 를 켭니다.

위 IP는 연구소 전용 서버가 아니라 GitHub Pages 공용 주소입니다.
출처: https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
