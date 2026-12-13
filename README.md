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

`tools/content.py`를 고친 뒤 아래 명령으로 전체 페이지를 다시 만듭니다 (Python 3 필요).

```
python3 tools/build.py
```

- 소식 추가: `NEWS` 목록 맨 위에 한 항목 추가 (썸네일 파일은 `assets/img/`에)
- 세미나 공지: `SEMINARS`에 추가. 비어 있으면 "예정된 세미나가 없습니다"로 표시
- 교육 프로그램, 협력 기관, 연혁, 연구 인프라: `PROGRAMS`, `PARTNERS`, `HISTORY`, `FACILITIES`
- 메뉴·머리글·바닥글: `tools/build.py`

HTML 파일을 직접 고쳐도 되지만, 그 뒤 `build.py`를 실행하면 덮어쓰이므로 한 가지 방식으로 통일하세요.

## 이미지

- 표지(`assets/img/hero.jpg`, `hero-1600.jpg`)는 이 사이트를 위해 새로 렌더링한 3D 이미지입니다.
  분해된 영구자석 전동기, 헤어핀 권선, 고정자·회전자 단면의 자속밀도 분포를 인천대 색상으로 표현했습니다.
  원본 장면은 `tools/cover/scene.html`(three.js)입니다.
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
