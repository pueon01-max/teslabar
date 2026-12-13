# Tesla Bar LED Board

화면 전체가 LED 전광판처럼 움직이는 테슬라 바 가상 브랜드 사이트예요. 베이프렌즈 면접용 가상 제안 시안이에요.
3D 제품은 Matter Lab(4컷 → 3D 오브제)으로 만든 프리즘 글라스 모델을 그대로 씁니다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 사이트 전체 (HTML·CSS·JS 한 파일) |
| `models/` | Matter Lab에서 내보낸 3D 제품 6종 (`.glb`, 텍스처 1024px webp로 압축) |
| `img/` | 맛 포스터, 아이폰7 감성 사진, 짤·도트 밈, 상세페이지 이미지 |
| `matterlab/inputs/<제품>/` | Matter Lab에 넣은 5컷 사진 (front·side·top·bottom·back) |
| `matterlab/settings.json` | 프리즘 글라스 재질 값 |
| `tools/` | 정면 사진으로 측면·윗면·바닥·뒷면을 만드는 스크립트, Matter Lab 자동 내보내기 스크립트 |

## 페이지 구성

1. **PICK ONE!** — 받침대 6개 위 3D 제품. 마우스를 올리면 떠오르고, 누르면 무대 앞으로 나와요. LED 색 4가지(PINK·ICE·GOLD·BLACKOUT).
2. **FLAVOR DROP!** — 전광판 맛 슬롯 + 3D 뽑기 기계. 캡슐을 열면 포스터가 도감에 모여요.
3. **MATCH YOUR NAILS** — 네일을 고르면 깔맞춤 제품과 손 사진이 바뀌어요.
4. **2AM PHOTO DUMP** — 드래그로 옮기는 사진 보드.
5. **SCENE BY SCENE** — 상세페이지 4종.

## 내 컴퓨터에서 열기

3D 모델을 불러오기 때문에 `index.html`을 더블클릭하면 안 열려요. 로컬 서버로 열어 주세요.

- **VS Code**: 확장 프로그램 *Live Server* 설치 → `index.html`에서 오른쪽 클릭 → *Open with Live Server*
- **터미널**: 이 폴더에서 `npx serve` 실행 → 나오는 주소(보통 http://localhost:3000) 열기

## GitHub Pages로 올리기

1. GitHub에 새 저장소를 만들고 이 폴더 내용을 그대로 올려요.
2. 저장소 **Settings → Pages** 에서 Branch를 `main`, 폴더를 `/ (root)`로 저장해요.
3. 1~2분 뒤 `https://<아이디>.github.io/<저장소 이름>/` 에서 열려요.

## 3D 제품을 바꾸거나 새로 만들 때

1. 제품 정면 누끼 PNG를 준비해요.
2. `python3 tools/synth4.py 정면.png matterlab/inputs/새제품` → front·side·top·bottom 생성
3. `python3 tools/synth_back.py matterlab/inputs/새제품/front.png matterlab/inputs/새제품/back.png` → 뒷면 생성
4. Matter Lab의 4컷 → 3D 오브제 탭에 5장을 넣고, `matterlab/settings.json` 값으로 재질을 맞춘 뒤 GLB로 내보내요.
5. `models/`에 넣고 `index.html`의 제품 목록(`const P=[...]`)에 한 줄 추가하면 끝이에요.

## 알아둘 점

- three.js는 jsDelivr CDN(0.170.0)에서 불러와요. 인터넷이 연결돼 있어야 해요.
- 하단 경고문구 영역은 placeholder예요. 실제 문구는 법령 기준으로 넣어 주세요.
- `tools/matterlab_export.py`는 Matter Lab을 로컬 서버(8766 포트)로 띄워 두고 Playwright로 자동 내보내는 참고용 스크립트예요.
