# 16주차 최종 발표 (리보틱스 2차 미팅) 출처

장별 출처의 전체 목록은 `build_deck.py` 의 각 장 `sources` 와 발표자 노트의 [Sources] 블록이다(`SCRIPT.md` 에는 넣지 않는다). 이 파일은 그림 · 영상 자산의 출처와 편집, 그리고 장별 원자료의 요약이다.

중간 미팅(2026-10-14)의 회의 기록은 로컬 전용이라 이 덱의 화면 · 원고 · 출처 어디에도 옮기지 않았다. 중간 미팅 때의 상태는 공개된 `week-07-1` 덱과 `week-08` 덱에서만 가져왔다.

## 자산

### 이전 주에서 그대로 복사 (sha256 앞 12자리가 원본과 같음)

| 파일 | 원본 | sha256 앞 12자리 | 쓴 장 |
|---|---|---|---|
| `r02_reloc.mp4` · `_poster.jpg` | `week-11/assets/` (출처 · 편집은 week-11 SOURCES.md · README.md) | 4bfea5135f79 · 1c823334018f | 02 |
| `t03_queue.mp4` · `_poster.jpg` | `week-11/assets/` | 32e4556809d6 · d6afd878e5f8 | 02 |
| `t04_trailer.mp4` · `_poster.jpg` | `week-11/assets/` | 6629fd664847 · 3ed8cf117600 | 05 |
| `l06_prebuilt_map.mp4` · `_poster.jpg` | `week-09/assets/` | 32bf08987187 · ed3eec396232 | 04 |
| `s07_cusp.mp4` · `_poster.jpg` | `week-12/assets/` | 59722969bba6 · 1dc1a99a236c | 06 |
| `s06_map.png` | `week-12/assets/` (`week-12/make_map.py` 로 생성) | 4041bcc4c508 | 09 |
| `c07_queue.png` · `c07_health.png` · `c07_summary.png` | `week-09/assets/` (가짜 차량 `console.mock_vehicle` 연결 캡처, 2026-10-28) | 19afacb4c7f3 · ef6dbfd35e38 · 00641276f57b | 12 |
| `h02_board_top.jpg` | `week-09/assets/` (EasyEDA 3D 렌더) | 521ca6e61062 | 13 · 14 |
| `hw_jetson.jpg` | `week-12/assets/` — NVIDIA 제품 페이지 이미지(© NVIDIA) | cedfdd9a5b9a | 13 · 15 |
| `hw_d435.jpg` | `week-12/assets/` — Wikimedia Commons, Marc Auledas, CC BY-SA 4.0 | 827096d78a72 | 13 · 15 |
| `hw_lidar.jpg` | `week-12/assets/` — 과제 브리프 3쪽 그림 | 69b399f182b6 | 13 |
| `riibotics-logo.png` | `week-12/assets/` (표지 파트너 표시) | 3b0a28b0f0aa | 표지 |
| `s06_raised.mp4` · `_poster.jpg` | `week-15/assets/` — ws1 `/home/projects/forklift/test_runs/la2a_smoke_83387ee6/conveyor_raised/run/view_chase.mp4`(sha256 7384de7a267dd584…, 정답 위치 실행 seed 0 성공)의 8–112 s 를 끊지 않고 4 배속 26 s | c51535550478 · 811f1cdace1c | 07 |
| `s03_drive.mp4` · `_poster.jpg` | `week-15/assets/` — 팀 폰 촬영 `docs/references/team-hardware/2026-12-09/videos/20261209_0146_teleop_drive.mp4`(로컬 전용) 13–49 s 1.5 배속, 사람 얼굴 구간 뺌 | a8bcb6fa416a · e242974851b8 | 18 |
| `h03_board_side.jpg` | `week-15/assets/` — 팀 사진 `photos/20261201_215956.jpg`(로컬 전용) 자름 | c6f3e70cc846 | 14 |
| `e_tower.png` | `week-15/assets/` — `artifacts/cad/steer-encoder-tower/render_tower_views.png` 첫 그림, 영문 제목 줄 뺌 | d8273e75bde3 | 17 |

### 이번에 만든 것

| 파일 | 원본 | 편집 | sha256 앞 12자리 | 쓴 장 |
|---|---|---|---|---|
| `th_aisle.jpg` | `s07_cusp_poster.jpg` 위쪽 영상(0,0,700,345) | 가운데 16:10 자르기 → 320 × 200 | f66e36f5a7c8 | 01 · 03 |
| `th_line.jpg` | `t03_queue_poster.jpg` | 같음 | 53d72f918944 | 01 · 03 |
| `th_random.jpg` | `l06_prebuilt_map_poster.jpg` | 같음 | 33c7f52a87eb | 03 |
| `th_trailer.jpg` | `t04_trailer_poster.jpg` | 같음 | 58f2ac94de6e | 03 |
| `th_console.jpg` | `c07_queue.png` | 같음 | 089ab2bdcad7 | (실패 중심 판에서 01 장 콘솔 행을 빼 지금은 안 씀) |
| `th_conveyor.jpg` | `s06_raised_poster.jpg` | 16:10 자르기 → 320 × 200 | fac37959eec6 | 01 · 03 |
| `th_truck.jpg` | `s03_drive.mp4` 9 s 프레임 | 차체 둘레 16:10 자르기 → 320 × 200 | 1f2d78ffc208 | 01 |
| `ns_toypallet.jpg` | `../week-05/assets/30_chassis_pallet.jpg` | 팔레트 부분 (610, 920)–(960, 1290) 자르기 | (커밋 참조) | 13 |
| `th_map.jpg` | `s06_map.png` | 가운데 16:10 자르기 → 320 × 200 | (파일 sha256 은 커밋 참조) | 01 |
| `h16_bench.png` | lightminn/forklift `docs/validation/2026-11-28-bench-console-c-browser.md` 의 캡처 `after_bench_driving.png`(가짜 차량 연결 화면) | 벤치 패널만 자름(200,100,1250,660) | 08890796f44a | 16 |
| `h17_stack.png` | lightminn/forklift `artifacts/cad/driver-fan-mount/jetson_stack/render_assembly_iso_fan_side.png` (git 무시, 로컬, README 개정 3) | 제목 줄 잘라냄(0,90,1362,1078) 후 흰 여백 잘라냄 | f0925db0a910 | 17 |
| `h17_encoder.png` | `artifacts/cad/rs550-encoder-mount/render_kth_assembly.png` (README 개정 6, 2026-12-02) | 왼쪽 그림만(0,40,890,930), 흰 여백 잘라냄 | b61d8cebd624 | 17 |
| `h17_cap.png` | `artifacts/cad/steer-shaft-magnet-cap/render_cap_fit_plate.png` | 오른쪽 그림만(800,170,1472,563), 영문 설명 잘라냄 | 9939d01f38de | 17 |

### 이번 렌더 (10 · 11 장)

ws1 Isaac 묶음 잡 23495, 스냅숏 `deck14_3c8cdc79`(lightminn/forklift main 3c8cdc79), 실행 폴더 `/home/projects/forklift/test_runs/deck14_3c8cdc79/`. riib 런처 기본값(learned 원거리 인식 · SLAM · `BOTTOM_DECK=auto`)에 `--robot-camera`, `VIEWS=quarter,chase`, 영상 켬, 판정용 프레임 저장 끔.

덱을 게시한 뒤(2026-12-03) ws1 원본은 보관 후 지웠다. 덱에 쓴 원본 넷과 세 `result.json` 은 `gdrive:forklift-archive/ws1-cleanup-20261203-c/deck14_sources/` 에 원래 상대경로 그대로(+ `SHA256SUMS`, sha256 앞 12자리가 아래 표와 일치, rclone check 7 파일 일치), 실행 폴더 전체와 스냅숏은 같은 폴더의 `deck14.tar.zst`(md5 일치)에 있다.

세 실행의 결과(`run/result.json`): `dk_epal_random_1_s0` success · phase complete, `dk_grounded_random_1_s0` success · phase complete, `dk_shelf_random_2_s0` success false · phase observe(`observe:all_candidates_exhausted:perception_no_pallet:support_unverified` — 원거리 6 관측 모두 비규격 후보(parametric:x, identity confirmed)로 맞췄으나 Isaac 에 작업 지시 하중이 없어 support_unverified · pickable=false 로 집기 보류, 옆면 단계 · 삽입 전환 0. 시험체 `shelf_closed` 는 팔레트 크기(0.80 × 0.60 × 0.144 m)에 옆면이 깊이 방향으로 막힌 받침대로 선반처럼 생기지 않았다. 이 실행의 영상은 2026-12-03 덱에서 내렸다). 묶음 종료 코드 1 은 이 거부 실행 때문이다. 세 실행 모두 SLAM 온라인 매핑(riib 장면은 승인된 조사 번들이 없음).

| 파일 | 원본(실행 폴더 `run/` 안, sha256 앞 12자리) | 편집 | 결과 sha256 앞 12자리 | 쓴 장 |
|---|---|---|---|---|
| `dk10_cam.mp4` · `_poster.jpg` | `dk_epal_random_1_s0/run/camera_rgb.mp4` (640 × 480, 251.4 s, 30fd5417d1db) | 106.7–139.0 s(옆면 검사 뒤 2차 관측 → 삽입 완료 136.3 s 뒤; 옆면 검사 25.0–106.7 s 생략), 2배속, 30 fps → 16.2 s; 포스터는 8 s 프레임 | 8f0f3971d8e1 · 394edee6b280 | 10 |
| `dk10_top.mp4` · `_poster.jpg` | `dk_epal_random_1_s0/run/transport.mp4` (1280 × 720, e75b422c7717) | 같은 구간 · 배속, 960 폭 | 93b99f34fc57 · a9788ff5729b | 10 |
| `dk11_grounded.mp4` · `_poster.jpg` | `dk_grounded_random_1_s0/run/view_quarter.mp4` (253.2 s, a1cc547d601b) | 107.0–253.2 s(옆면 검사 뒤 2차 관측 → 임무 완료; 옆면 검사 25.0–107.0 s 생략), 6배속 → 24.4 s, 960 폭; 포스터 3 s | abc528f33853 · 4c4dbf068129 | 11 |
| `th_recog.jpg` | 이전 `dk10_cam_poster.jpg`(= `camera_rgb.mp4` 50 s 프레임) | 가운데 16:10 자르기 → 320 × 200 | 2c1bd8ce27e8 | 01 |

지게차 카메라 영상의 초록 상자와 「팔레트 1.43 m」 같은 거리 표시는 러너가 렌더에 그린 대상 표시다(고른 대상 하나에만 붙음). 영상의 경로 색(접근 파랑 · 운반 주황 · 복귀 보라 · 하역 초록 고리)은 06 장과 같은 riib 표시 색이고, 10 · 11 장 범례가 그 색이다.

## 장별 원자료 요약 (lightminn/forklift)

| 장 | 원자료 | 쓴 값 |
|---|---|---|
| 01 | `week-07-1` 01 장 표, 아래 각 장 문서 | 중간 미팅 때 상태와 지금 |
| 02 | `docs/validation/2026-11-06-ct-status-survey.md` | 연속 이송 흐름, 세 임무 완주 시뮬 466 s(week-11 03 장 영상의 실행) |
| 03 | `week-08`(시연 시나리오 5종 · 축척), 07 장 원자료(컨베이어 0.13 m 받침 SLAM 3/3; 12-03 판의 「0.14 m 시험 예정」을 대체), CT 조사, `week-11`(트레일러 5/5), `week-12`(좁은 통로 10/10) | 시나리오별 결과 |
| 04 | CT 조사 `missions.csv`, `week-08` | 일자 · 랜덤 배치 3개 연속 이송 8회 중 7회 완주(운영 두 팔, 팔을 합친 비율은 쓰지 않음 — 11주차 03 장과 같은 집계), 중간 미팅 무렵 단일 이송 일자 2/5 · 랜덤 1/4 |
| 05 | `week-11` 04 장, PR #91 | 트레일러 반출 5/5, 꺼낸 뒤 직진 후진 여유 |
| 06 | `docs/validation/2026-11-16-aisle-short-cusp-arc.md` 2 절, `week-12` 07 장 | 짧은 곡선 90 → 18, 운반 재계획 16 → 8(순응 타이어 전 모형), 무작위 통로 10종 완주(순응 타이어 적용 기본 설정) |
| 07 | `docs/validation/2026-12-05-conveyor-sparse-scan-gate.md`, `docs/validation/2026-12-04-lift-height-a2b2-isaac.md`, `docs/plans/2026-12-08-real-raised-surface-17a.md` | 받침 → 받침(0.13 m) SLAM 3/3 · 하역 오차 13.1 / 17.3 / 27.6 mm, 바닥 → 선반 칸(0.13 m) SLAM 3/3 · 6.4 / 6.8 / 8.5 mm, 실차 경로 받침 → 바닥 HIL |
| 08 | CT 조사 `missions.csv`, `src/forklift_core/mission/delivery.py` | 하역 오차 82건 중앙 14.7 · p90 33.1 · 최대 43.9 mm, 판정선 80 mm |
| 09 | `docs/validation/2026-11-30-slam-loc-accuracy.md` 4.1, `2026-11-16-reloc-observe-move.md` | 위치 p90 3.3–5.3 cm · 최대 7.1 cm, 오도메트리만 0.55–0.82 m; 초기 위치 83곳 중 67곳 · 틀린 확정 0 |
| 10 | PR #57, PR #51, `docs/design/2026-10-15-pallet-recognition-generality.md` | 합성 8,160 장면 · 재현율 98.6 %, 추적 정체 오류 0, 융합 20 mm · 2°(1.3–1.5 m) |
| 11 | `docs/validation/2026-11-19-bottom-deck-structure-isaac.md`, `docs/validation/2026-10-20-bottom-deck-side-evidence.md`, ADR 0004 D6, 사용자 결정 2026-12-03 | structure 켬: 일반 · 밑판 없는 팔레트 각 3/3 완주, 주기 +73.2–86.5 s; 끔 대조(10-20, 이전 버전): 밑판 없는 팔레트 3/3 완주; structure 검사는 기본에서 끄고 옵션으로 남기기로 결정(코드 전환 전) |
| 12 | PR #87 · #90 · #93 · #95 | FMS 제품 7종 조사 → 대기열 · 상태 경보 · 실적 요약 |
| 13 | `week-11` 09 장 | 전력 · 제어 계통 |
| 14 | `docs/validation/2026-11-24-arrival-day.md` 2 절, `week-11` 10 장 | 11-24 조립 · 굽기, 링크 30 s 틈 0 · 왕복 최대 9.14 ms; V1.0 최종판(사용자 결정 2026-11-18) |
| 15 | `docs/validation/2026-11-17-hw-day.md` | H743 600 s 틈 0 · 왕복 최대 10.26 ms, Jetson 부하 최대 29.6 ms, D435i 399.8 · 200.1 Hz, A2M12 는 12-09 Jetson 연결 · 원격조종 중 콘솔 장애물 지도 표시 |
| 16 | `docs/validation/2026-11-30-bench-console-real-board.md`; 2026-12-02 벤치는 총괄 세션 기록 | 거리 정지 목표 2,048 · 차단 2,055, 유지 끝 오차 0; 모터축 199.9 rev/s(바퀴 15.6 rad/s), 4 A 제한 12.9 s · FAULT 0; 속도 모드는 정착 실행 없음 |
| 17 | `artifacts/cad/*` README | 개정 이력 |
| 18 | `docs/validation/2026-12-08-steering-zero-range.md`, 총괄 세션 기록(12-08 첫 주행) | 조향 반범위 30.32°(690 카운트), 바퀴 L · R 반대 → 오른쪽 반전, 출발 5.6 A · 보드 보호 5 → 10 A, 명령 유효 0.3 → 1.0 s · Wi-Fi 절전 끔, 엔코더 두 바퀴 · 조향 정상(사용자 2026-12-09) |
| 19 | 총괄 세션 기록 | 남은 순서(실차 지도 작성 → 실차 운반 임무), 시점은 화면 · 원고에서 뺌(사용자 2026-12-09) |
| 20 | `week-08`, PR #99 | 확인 요청 항목 |

2026-12-02 벤치 값은 Jetson 의 `~/bench_runs/` 에만 있고 저장소 사본이 없다. 값은 총괄 세션이 전한 기록과 콘솔-실차자율 세션의 확인으로만 대조했다.
- 같은 날 이어서(총괄 지시): 10 장 표에서 측면 구조 확인 행과 원고의 옵션 설명을 지웠다(회사 청중에게 내부 옵션 정리는 필요 없음). 10 장 영상도 옆면 검사 구간을 잘라 냈다(검사 끔 실행 10-20 은 영상이 없음, `ws1-cleanup-20261023-bd` 의 `bd_b.files.tsv` 에 `result.json` 만). 자른 사실은 출처에만 남기고 캡션 · 원고에서는 뺐다. 01 장 원고는 「밑판 없는 팔레트도 집습니다」.
