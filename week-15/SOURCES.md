# 15주차 출처

장 번호는 화면 제목 번호다(표지 다음 01 부터): 01 14주차 이후 진행, 02 자체 메인보드 제작, 03 엔코더 장착 부품, 04 차체 배선과 탑재, 05 원격조종 첫 주행, 06 첫 주행에서 맞춘 값, 07 콘솔 센서와 부품 상태, 08 높은 받침 시뮬레이션, 09 남은 과제와 다음 계획.

쪽별 출처의 전체 목록은 `build_deck.py` 의 각 장 `sources` 와 발표자 노트의 [Sources] 블록이다(`SCRIPT.md` 에는 넣지 않는다). 화면 문구는 agy(Gemini 4 Neon High)가 원재료만 받아 썼다. 원재료와 어긋난 칸은 사실만 적어 되돌려 다시 쓰게 했다(2 회: 거치대 출력 날짜 · 조향 그림 부호 · 바퀴 각도 눈대중 표기, 자석 칼라 위치 · 계기판 확대 사진 캡션). 03 장은 장착 사실이 확인된 뒤 agy 가 다시 썼다. 07 장 부품 표와 02–04 장(하드웨어 강조, 사용자 요청을 총괄이 전달)은 같은 날 추가 요청으로 받았다. 발표 원고(`SCRIPT.md`)는 Claude 가 직접 썼다.

## 로봇 저장소 (lightminn/forklift, main 7c29750d 기준)

| 자료 | 쓴 곳 |
|---|---|
| `docs/references/team-hardware/2026-12-09/` **(로컬 전용, 공개 저장소에 없음)** | 02–05 · 07 장 사진 · 영상의 원본: 2026-12-01 · 12-02 폰 사진 8 장, 12-09 01:46 원격조종 영상 2 개, 12-09 콘솔 화면 녹화 2 개(파일별 md5 는 그 폴더 README) |
| `docs/references/team-hardware/2026-10-28/` (로컬 전용) | 02 장: 메인보드 V1.0.0 3D 렌더(9 주차 `h02_board_top.jpg` 와 같은 파일), 외곽 114.173 × 91.567 mm, 회로도의 12 V 입력 보호 · 5 V · Jetson 19 V 승압, WeAct STM32H743 코어 보드 헤더 |
| `docs/validation/2026-11-24-arrival-day.md` | 02 장: 11-24 납땜 · 조립 뒤 첫 굽기. 납땜 중 전원 레일 수리 경위는 화면 · 원고에 넣지 않음 |
| `artifacts/cad/driver-fan-mount/README.md` (git 무시 산출물) | 02 장: 8025 팬이 드라이버 넷(뒤 L · R, 조향, 승강)과 방열판에 바람 |
| `docs/references/team-hardware/2026-10-26-adapter-print/` (로컬 전용) | 03 장 사진 1: 모터 뒤축(3 mm)에 끼운 자석 칼라(9 주차 `h05_mounted.jpg`) |
| `artifacts/cad/rs550-encoder-mount/`, `steer-shaft-magnet-cap/`, `steer-encoder-tower/` (git 무시 산출물) | 03 장 그림 2–4(설계 렌더). 사용자 답(총괄 전달, 2026-12-09): 세 부품 모두 출력해 실차에 달았고 12-08 첫 주행에 썼다(타워 README 의 12-04 「not printed yet」 이후). 실물 사진이 없어 렌더를 쓰고 캡션에 「설계 렌더」라고 밝혔다 |
| `docs/validation/2026-12-08-steering-zero-range.md` **(측정값, 2026-12-08)** | 06 장 그림 · 표 2행: 차를 들어 듀티 ±0.3 으로 각 끝 두 번, 왼쪽 cum +300 · 원시 187, 오른쪽 cum −390 · 원시 3593, D = 690 카운트(4,096 = 360°) → 반범위 345 카운트 = 30.32°, 가운데 원시 3938 = 영점, 왼쪽이 +. 앞바퀴는 눈대중 20–30° |
| 총괄 기록(2026-12-08 밤 – 12-09) | 05 장 연결 구조, 06 장 표 1 · 3 · 4 행(바퀴 L · R 반대 → R 부호 뒤집음, 오른쪽 끝까지 꺾고 출발 시 L 5.6 A 로 보드 과전류 5 A 정지 → 10 A(모터 구속 수치, 사용자 결정) · DRV8244 내부 보호 유지, 브라우저 입력 약 0.2 s 끊김 → 명령 유효 0.3 s 만료 → Jetson Wi-Fi 절전 끔 · 유효 1.0 s(사용자 결정)), 07 장(D435i · A2M12 연결, 움직이면 지도 지워짐 = L 엔코더 부호 반대 · R 신호 없음), 09 장 계획 |
| PR #760 · #764 | 07 장: 원격조종 중 부품이 없거나 무효면 그 기능만 끄고 계속, 부품별 끄기 |
| `docs/validation/2026-12-05-conveyor-sparse-scan-gate.md` | 08 장 표 1행: conveyor_raised MODE=slam s0–s2 성공, 배달 오차 17.3 / 27.6 / 13.1 mm |
| `docs/validation/2026-12-04-lift-height-a2b2-isaac.md` | 08 장 표 2행: aisle_rack_level MODE=slam s0–s2 성공, 배달 오차 6.8 / 8.5 / 6.4 mm |
| `docs/plans/2026-12-08-real-raised-surface-17a.md` | 08 장 표 3행: 실차 경로의 받침 집기 → 바닥 놓기, HIL 시험 |
| `docs/validation/2026-12-09-gpu-ransac-count.md` | 09 장 표 4행: ws1 RTX 5070 Ti 에서 Jetson 판 버전으로 결과 동일, 읽기 시간 비 0.51–0.58, 채택은 Jetson 측정 뒤 |
| `presentation week-14/build_deck.py` 07 장 | 01 장 「14주차 계획」 칸, 12 월 중 실차 운반 목표 |

## 그림 · 영상

사람 얼굴이 보이는 사진(12-01 `220017` 등)과 영상 구간은 쓰지 않았다. 사진은 PIL 로 잘라 EXIF 없이 다시 저장했다. 화면 녹화는 브라우저 전체화면이라 주소창 · 탭 · 계정이 보이지 않는다.

| 파일 (sha256 앞 12자리) | 출처 | 편집 |
|---|---|---|
| `h03_board_render.jpg` (521ca6e61062) | `week-09/assets/h02_board_top.jpg` 와 같은 파일 | 그대로 |
| `h03_board_side.jpg` (c6f3e70cc846) | `photos/20261201_215956.jpg` | (450, 700)–(3300, 2950) 자름, 폭 1000 |
| `h02_stack.jpg` (ce24d26887b4) | `photos/20261201_220005.jpg` | 묶음 둘레로 자름, 폭 1000 |
| `e_collar.jpg` (3f158773cb60) | `week-09/assets/h05_mounted.jpg`(원본 2026-10-26 `20261026_145743.jpg`) | 그대로 |
| `e_mt.png` (df96ba9bf6a7) | `rs550-encoder-mount/render_mt_assembly.png` | 왼쪽 조립 그림만 (0, 40)–(880, 930), 영문 제목 줄 뺌 |
| `e_cap.png` (9939d01f38de) | `week-14/assets/h17_cap.png` 와 같은 파일(`steer-shaft-magnet-cap/render_cap_fit_plate.png` 자름) | 그대로 |
| `e_tower.png` (d8273e75bde3) | `steer-encoder-tower/render_tower_views.png` | 첫 그림만 (0, 30)–(540, 762), 영문 제목 줄 뺌 |
| `h04_under.jpg` (0fbe1052e965) | `photos/20261201_203317.jpg` | 왼쪽 1050 px(뒤에 앉은 사람) 뺌, 서 있는 사람 얼굴은 원래 화면 밖, 폭 1000 |
| `h02_dash.jpg` (8f7d71f596a9) | `photos/20261201_204841.jpg` | 폭 1000 |
| `h04_dash_close.jpg` (ea1990b5d84c) | `photos/20261201_204850.jpg` | 폭 1000 |
| `s03_drive.mp4` (a8bcb6fa416a) · 포스터 (e242974851b8) | `videos/20261209_0146_teleop_drive.mp4`(폰 74.3 s) | 13–49 s 를 1.5 배속(24 s), 1280 × 720, 소리 없음; 앞뒤 사람 얼굴 구간 뺌 |
| `s03_console.jpg` (dc19117847ff) | `screencasts/Screencast_20261209_012443.mp4` 20 s 프레임 | 폭 720 |
| `s03_stack.jpg` (e0c24371450a) | `photos/20261201_220005.jpg` | 자름, 폭 520 |
| `s03_truck.jpg` (0001b1b705aa) | 원격조종 영상 30 s 프레임 | 차 둘레로 자름, 폭 520 |
| `s05_console.mp4` (e9ee352baa66) · 포스터 (51e66289d651) | `screencasts/Screencast_20261209_012443.mp4`(83.1 s, 2880 × 1800) | (340, 260) 부터 1950 × 1540 만 자름(지도 · 카메라 · 깊이), 2 배속 41.6 s, 1152 × 910 |
| `s06_raised.mp4` (4b7ad169bab2) · 포스터 (f458b7793290) | ws1 `/home/projects/forklift/test_runs/la2a_smoke_83387ee6/conveyor_raised/run/view_chase.mp4`(sha256 7384de7a267dd584…, MODE=truth 정답 위치 seed 0 성공, 131.5 s 1280 × 720) | 10–56 s 와 88–112 s 를 각각 3 배속으로 이어 23.3 s; 화면 캡션에 「정답 위치」, 표는 SLAM 실행 결과 |
| 06 장 조향 범위 그림 | 위 측정값으로 `build_deck.py` 가 그린 SVG | 센서 기준 각도(바퀴 각도가 아님) |
| `riibotics-logo.png` | 이전 주와 같음 | — |
