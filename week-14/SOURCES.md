# 14주차 출처

장 번호는 화면 제목 번호다(표지 다음 01 부터): 01 12주차 이후 진행, 02 메인보드로 모터 구동, 03 모터 위치 제어 시험, 04 바퀴 모터 속도와 한도, 05 3D 프린트 부품, 06 SLAM 위치 정확도, 07 다음 계획. 구성안의 06 장(승강 원점 · 높이)과 09 장(실차 지도 준비)은 총괄 결정(2026-12-03)으로 07 장 표에 접었다.

쪽별 출처의 전체 목록은 `build_deck.py` 의 각 장 `sources` 와 발표자 노트의 [Sources] 블록이다(`SCRIPT.md` 에는 넣지 않는다). 화면 문구는 agy(Gemini 4 Neon High)가 썼고(06 장 영상 범례의 경로 이름 넷은 12주차 agy 문구, 「지도에 없는 상자」는 이 덱 06 장 agy 문구를 그대로 씀), 원재료와 어긋난 칸은 사실만 적어 되돌려 다시 쓰게 했다(4 회: 03 헤드라인 · 03 표 1행, 04 주석 1, 05 마운트 이름, 06 헤드라인 · 주석).

## 로봇 저장소 (lightminn/forklift, main fa0c9795 기준)

| 자료 | 쓴 곳 |
|---|---|
| `docs/validation/2026-11-24-arrival-day.md` | 01 · 02 장: 메인보드 V1.0 을 11-24 에 납땜 · 조립하고 첫 굽기(S0) |
| `docs/plans/2026-11-27-bench-console.md`, `docs/validation/2026-11-28-bench-console-c-browser.md` | 02 장 세 줄: Jetson 이 USB 로 굽기, 노트북 브라우저 접속, 축 · 방식 · 세기 · 시간 선택, 실행마다 기록 |
| `docs/validation/2026-11-30-bench-console-real-board.md` **(측정값, 2026-11-30)** | 03 장 막대 · 표 1행: 조향(M, KTH 절대 엔코더 4,096 카운트/회전) 목표 2,048 → 2,055 에서 출력 차단 → 그 뒤 약 1,450 카운트(약 0.35 회전) 더 돎(④ 거리 시험); 위치 유지 10 s 끝 오차 0(⑥, 따로 한 시험) |
| 총괄 기록(2026-12-02 벤치) — 리보틱스 2차 덱 `week-16`(2026-12-09 까지 `week-15`) 16 장과 같은 출처 **(측정값, 2026-12-02)** | 03 장 표 2행: 실행 `hold_L_20261202_230907`(Jetson `~/bench_runs/`, 저장소 사본 없음), 바퀴(L) 위치 유지 중 손으로 축을 잡음, 전류 제한 4 A, 12.9 s, FAULT 0 · TSD 0 · driver_status 0xC0, 놓자 목표로 복귀. Jetson 원자료는 이 세션에서 다시 읽지 못함(ssh 이름 해석 실패) |
| `docs/validation/2026-12-02-encoder-jump-limit-bench.md` **(측정값, 2026-12-02)** | 04 장 막대 · 주석: L 단독 · 무부하 · 12 V(사용자 구두 확인), duty 1.0 최고 199.9 rev/s(정상 198–199), duty 0.49 93 rev/s; 13 V 환산 216.6; × 1.25 → 바퀴 21.3 rad/s ≈ 모터축 271 rev/s(감속비 80 은 추정); 옛 점프 문턱 약 153 rev/s; duty 0.74 부근부터 카운트 정지(그때 약 148 rev/s, 원인은 해석이라 화면에서 단정하지 않음); R 은 L 값 적용(사용자 판단); 운전 상한 8 rad/s 그대로 |
| `docs/validation/2026-11-30-slam-loc-accuracy.md`, `…/results/compact.json` | 06 장 그래프 · 주석: N(상자 없음) / O(지도에 없는 상자 4 개, 0.6 × 0.6 × 1.5 m, `boxes_line_m.json` · `boxes_random_m.json`) × line_m · random_m × seed 0–3. 세션별 applied position_max(cm): N line 7.14 / 6.39 / 7.14 / 5.83, O line 5.45 / 5.89 / 6.21 / 5.31, N random 4.29 / 5.02 / 4.40 / 4.21, O random 4.78 / 4.24 / 4.27 / 4.30 → 장면별 최대 7.1 · 6.2 · 5.0 · 4.8. odometry 최대(N 세션): line 62.3, random 82.3. path_m: line 약 111–114 m, N random 약 113 m, **O random 약 60 m**(두 번째 임무 멈춤, 원인 미확인 — 원고에 한 줄, 화면 소개 줄의 「약 113 m」는 나머지 세 팔 기준). 짝별 p90 변화(O − N) −0.81 ~ +0.29 cm, 문턱 1 cm, 8/8 안 |
| `docs/plans/2026-12-03-lift-homing-bench-procedure.md`, `docs/plans/2026-12-03-real-survey-map.md`, `docs/plans/2026-12-02-gyro-g4-measurement.md` | 07 장 표: 승강 바닥 감지 원점(벤치 화면 구현, 실물 시험 전), 수동 주행 스캔 · 바퀴 기록 도구(LiDAR 미연결), D435i 자이로 방향 보정 비교(결과 전) |
| `presentation week-12/build_deck.py` 08 장 | 01 장 「12주차 계획」 세 줄 |

## 그림 · 영상

실물 사진은 쓰지 않았다(총괄 결정 2026-12-03). 하드웨어는 설계 렌더와 콘솔 화면으로 보인다.

| 파일 (sha256 앞 12자리) | 출처 | 편집 |
|---|---|---|
| `h02_board_top.jpg` (521ca6e61062) | 이 저장소 `week-09/assets/h02_board_top.jpg` — 메인보드 V1.0 EasyEDA 3D 렌더 | 그대로 |
| `s02_bench.png` (521c52a9821c) | 로봇 저장소 `docs/validation/assets/2026-11-28-bench-console-c/after_bench_driving.png`(모의 차량에 연결한 벤치 콘솔 캡처) — 그 그림을 (200,100)–(1250,660) 으로 자른 1050 × 560 판에서 다시 위아래를 잘라 1050 × 410(+0+78) | 화면 캡션에 「모의 차량 연결 예시」 |
| `h17_stack.png` (f0925db0a910) | 로봇 저장소 `artifacts/cad/driver-fan-mount/jetson_stack/render_assembly_iso_fan_side.png`(git 무시 산출물, 원본 c4d55310764c, 1362 × 1078) | 부품 둘레로 잘라 1255 × 919 |
| `h17_encoder.png` (b61d8cebd624) | `artifacts/cad/rs550-encoder-mount/render_kth_assembly.png`(원본 ec71af47686d, 1780 × 930; README: mt = 바퀴 L/R, kth = 조향 M / 승강 H) | 조립 그림 하나만 잘라 429 × 779 |
| `h17_cap.png` (9939d01f38de) | `artifacts/cad/steer-shaft-magnet-cap/render_cap_fit_plate.png`(원본 0833b4167a53, 1472 × 694) | 잘라서 661 × 390 |
| `s06_boxes.mp4` (58952a7d2ffd) · `s06_boxes_poster.jpg` (1bbea909a04d) | ws1 Isaac 렌더(2026-12-03, isaac_array 잡 23692, 11 분 26 초, 스냅숏 `d14w_fa0c9795` = 로봇 main fa0c9795): `test_runs/deck14w/runs/d14w_O_line_m_s0/live/epoch_1/run/transport.mp4`(탑뷰 1280 × 720, 143.0 s, sha256 3408abe80debeb82…). 장면은 `tools/slam_scene_variant.py` + `boxes_line_m.json` 으로 만든 line_m + 상자 넷(0.6 × 0.6 × 1.5 m; 결과 시험의 O 장면과 같은 sha256 8a0fbed9…), 조사 지도 `line_m_team_spec_quantized_0ff9e3bdff13` 에서 위치 추정(START_RELOC=off, seed 0, 임무 P-1 → D-1 한 번: done, 하역 오차 6.1 mm). 같은 실행의 `view_quarter.mp4`(db9b9325c904…)는 쓰지 않음 | (60, 0)부터 1080 × 720 을 잘라 4 배속 · 960 × 640 · 소리 없음, 포스터는 9 s 프레임. 겹친 선 색은 경로 표시(접근 · 운반 · 복귀, 하역 고리), 베이지 상자는 렌더에서 뽑은 색으로 범례 |
| 03 · 04 · 06 장 막대 그림 | 위 표의 측정값 · 결과 값으로 `build_deck.py` 가 그린 SVG | 03 장은 시간 기록이 아니라 눈금 위 구간(11-30 기록에는 움직이는 중 카운트가 없음) |
| `riibotics-logo.png` | 이전 주와 같음 | — |
