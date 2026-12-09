"""Build the Riibotics second-meeting UOS web deck (week 15) and its Korean speaker script.

Run from any directory with Python 3. No third-party build dependencies.

Second meeting with Riibotics (2026-12, after the 2026-10-14 midterm meeting, week-07-1): only the important,
high-impact progress since the midterm, at about the midterm's length (19 slides). Order as at the midterm: summary ->
software (Isaac Sim) -> hardware (moving the software onto the truck) -> conclusion (schedule) -> questions.
A teammate inserts his own multi-vehicle traffic slide after the console slide: add one `add(...)` call after the
console block; slide numbers in the titles come from the order (build()), so nothing else needs renumbering.

Screen text is agy's (Gemini 4 Neon High), written from per-slide raw material for an audience that does not know the
project's history (project memory deck-self-explanatory-for-outsiders) in the formal company style; the narration is
written directly (script-md-no-agy). The midterm meeting records are local only: nothing from them is quoted here.
"""
from html import escape
from pathlib import Path
import json
from hashlib import sha256


ROOT = Path(__file__).resolve().parent

# Screen text of slides 01-19, written by agy (Gemini 4 Neon High, 2026-12-03) from per-slide raw material for an
# outside audience in the formal company style; one round sent back (S02/S07/S15/S16/S18/S19 facts, meeting
# specifics kept off the public page) and the chart labels added; a third round fixed S03_CAP1 (no console in that clip), S11_BAND (73-86 s, then shortened to one line; spacing only aligned to the rest of the deck) and S10_CAP1 (the new clip marks only the chosen pallet);
# facts checked against the result documents.
TXT = {
    'S01_TITLE': '자율 지게차\\n2차 개발 현황',
    'S02_NAME': '중간 미팅 이후 진행 현황',
    'S02_HEAD': '시뮬레이션 5종 완주 이후 남은 실패 사례와 실차 보완 과제',
    'S02_TH': '항목 | 현재 상태 | 남은 실패와 과제',
    'S02_R1': '시연 시나리오 | 5종 모두 시뮬레이션 자율 완주<br>컨베이어는 0.13 m 받침 기준 | 좁은 통로 전환점 재계획 (조향 미해결)<br>컨베이어 실제 높이 미반영',
    'S02_R2': '운반 임무 | 시작 위치 탐색 후<br>팔레트 3개 연속 이송 | 재관측 평면 1° 기울어 정지 1회<br>S자 경로 이탈 1회 (원인 미확정)',
    'S02_R3': '팔레트 인식 | 학습 모델로 다중 팔레트 분리<br>밑판 없는 팔레트도 적재 | 실제 D435i 1 m 안 인식 실패<br>전용 형식 보완 중, 다리형 선반 위험',
    'S02_R4': 'LiDAR 위치 추정 | 지도 기반 시작 위치 탐색 구현<br>운용자 대략 지정 시 88 % 구제 | 반복 선반 구역 자율 탐색 실패<br>16/84 실패 (오인식 0)',
    'S02_R5': '하드웨어 | 메인보드 V1.0 차체 장착<br>12월 8일 첫 원격조종 주행 | 조향 유격 보정, 포크 높이 센서 연결<br>직진 틀어짐 측정',
    'S02_BAND': '(없음)',
    'S03_NAME': '운반 임무 전체',
    'S03_HEAD': '초기 위치 추정부터 팔레트 3개 연속 이송 · 복귀까지 자율 수행',
    'S03_CAP1': '사전 지도 기반 초기 위치 추정 후 팔레트 1개 이송 (상부 시점)',
    'S03_CAP2': '일자 배치 팔레트 3개 연속 이송 및 출발점 복귀 (상부 시점)',
    'S03_TH': '단계 | 내용',
    'S03_R1': '초기 위치 · 인식 | LiDAR 사전 지도 정합, 카메라 인식',
    'S03_R2': '적재 · 하역 · 복귀 | 팔레트 3개 연속 이송 후 출발점 복귀',
    'S03_BAND': '(없음)',
    'S04_NAME': '시연 시나리오 5종',
    'S04_HEAD': '시나리오 5종 모두 완주했으나 전환점 재계획과 재관측 정지가 남음',
    'S04_TH': '시나리오 | 실패했던 점 | 원인과 조치',
    'S04_R1': '좁은 통로 rack | 전·후진 전환점 방향 오차 0.05 rad 초과<br>78회 중 7회 정지 후 재계획 (모두 회복) | 짧은 곡선 영향 가설 (원인 미확정)<br>0.6 m 미만 비용 추가로 재계획 16→8',
    'S04_R2': '컨베이어 이송 | 하역지 회전 중 위치 0.30–0.41 m 튐<br>운반 끝 3회 모두 실패 | 반사점 8–29 스캔 수용 확정 → 150 미만 제외<br>5회 모두 완주 (승강 한계로 높이 0.13 m)',
    'S04_R3': '일자 배치 | 삽입 직전 근거리 재관측에서<br>팔레트 미검출 (중간 미팅 무렵) | 밑판 높이 깊이 점 부족으로 포켓 미검출<br>원거리 확인 팔레트는 밑판 제외 후 재검출',
    'S04_R4': '랜덤 배치 | 뒤 팔레트 겹쳐 횡 최대 9.8 cm 어긋남<br>남은 실패는 재관측 평면 1° 기울어 정지 1회 | 현재 연속 이송 8회에서 겹침 실패 재발 없음<br>평면 오차는 동일 영상 200회 중 196회 정상',
    'S04_R5': '트레일러 | 팔레트 꺼낸 직후 입구 안에서 돌다<br>벽 쪽 금지 영역에 걸려 운반 정지 | 적재 화물이 입구 회전 중 금지 영역 침범<br>약 0.35 m 곧게 후진 후 계획 → 5회 완주',
    'S04_BAND': '실제 지게차(2.8 × 1.13 m) 대비 개발 차량 크기로 시연 환경을 축소해 검증했습니다 (길이 0.52배 · 폭 0.56배)',
    'S05_NAME': '팔레트 연속 이송',
    'S05_HEAD': '3개 연속 이송의 남은 실패 원인은 재관측 평면 오차와 S자 경로 이탈',
    'S05_TH': '단계와 시기 | 실패 원인 | 변경과 현황',
    'S05_R1': '근거리 재관측<br>10월 단일 (2회) | 밑판 높이 깊이 점 부족,<br>포켓 개구 패턴 미검출 | 원거리 확인 팔레트는<br>밑판 높이 제외 재검출',
    'S05_R2': '삽입선 정렬<br>10월 단일 (2회) | 뒤 팔레트 겹침으로<br>최대 9.8 cm, 6° 오차 | 현재 연속 이송 8회에서<br>겹침 실패 재발 없음',
    'S05_R3': '하역 위치<br>10월 단일 (2회) | 판정선 8 cm 초과<br>(9.5 cm, 9.8 cm) | 82건 중앙값 14.7 mm<br>(별도 장)',
    'S05_BAND': '(없음)',
    'S06_NAME': '트레일러 내부 반출',
    'S06_HEAD': '적재 직후 직진 후진으로 트레일러 입구 이탈 후 하역까지 완주',
    'S06_TH': '항목 | 내용',
    'S06_R1': '기존 문제 | 벽으로 막힌 입구 내 선회 중 걸려 정지',
    'S06_R2': '개선 방법 | 경로 계획 전 약 0.35 m 직진 후진 이탈',
    'S06_R3': '검증 결과 | 트레일러 반출부터 하역까지 5회 모두 완주',
    'S06_BAND': '(없음)',
    'S07_NAME': '좁은 통로 rack 경로 개선',
    'S07_HEAD': '짧은 곡선 비용 추가로 재계획 16→8, 추종 실패와 조향 보정이 남음',
    'S07_TH': '항목 | 실패와 원인 | 조치와 향후 과제',
    'S07_R1': '전환점<br>재계획 | 0.05 rad 초과 7/78 (확정)<br>짧은 곡선 가설 (미확정) | 0.6 m 미만 곡선에 비용 추가<br>짧은 곡선 90→18, 재계획 16→8',
    'S07_R2': '최소 길이<br>강제 안 | 대안 경로가 없는 배치에서<br>경로 계획 자체가 실패 | 강제 대신 비용 방식 채택<br>완주율 유지, 운반 재계획 감소',
    'S07_R3': '경로 추종<br>실패 | 10 배치 중 1회 운반 중 실패<br>여유 부족과 응답 복합 유형 | 순응 타이어 모형 시 완주하나<br>근본 문제 해결은 아님',
    'S07_BAND': '(없음)',
    'S08_NAME': '하역 위치 정확도',
    'S08_HEAD': '연속 이송 하역 82건 모두 판정선(80 mm) 이내, 중앙값 14.7 mm',
    'S08_TH': '항목 | 값',
    'S08_R1': '평가 대상 | 연속 이송 하역 82건 (수평 거리 오차)',
    'S08_R2': '중앙값 · p90 | 14.7 mm · 33.1 mm',
    'S08_R3': '최대 오차 · 판정선 | 43.9 mm (80 mm 이내 전부 통과)',
    'S08_R4': '위치 보정 | 하역 구역 LiDAR 표지 스캔 정합',
    'S08_BAND': '(없음)',
    'S09_NAME': 'LiDAR 위치 추정',
    'S09_HEAD': '반복 선반에서 자율 탐색 16/84 실패, 운용자 지정으로 88 % 구제',
    'S09_TH': '항목 | 실패와 원인 | 조치와 향후 과제',
    'S09_R1': '시작 위치<br>자율 탐색 | 반복 선반 16/84 실패<br>후보 경합 11 등 (오인식 0) | 0.3 m 이동은 2/16으로 미채택<br>운용자 지정 시 88 % 구제',
    'S09_R2': '운용자<br>오지정 위험 | 6 m 옆 이웃 칸 오지정 시<br>출발 검사 4/4 통과 위험 | 지정 출발 시 자율 임무 차단<br>구현 완료 (실차 검증 남음)',
    'S09_R3': '스캔 부족과<br>환경 변화 | 일자 출발 스캔 부족으로 미시도<br>상자 6개 추가 시 출발 거부 | 저속 이동 재시도 제안 (미구현)<br>상자 거부는 안전 측 동작',
    'S09_BAND': '반복 구조 구역은 운용자가 후보 중 선택하며, 실차는 등록된 시작 위치에서 출발하는 것이 기본입니다',
    'S10_NAME': '다중 팔레트 인식과 추적',
    'S10_HEAD': '옆 칸 오선택을 고쳤으나 규격 맞춤 누락과 실차 인식 검증이 남음',
    'S10_CAP1': '재관측 후 포크 삽입 (카메라 시점)',
    'S10_CAP2': '재관측 후 삽입 주행 (상부 시점)',
    'S10_TH': '항목 | 실패 원인과 조치',
    'S10_R1': '옆 칸<br>오선택 | 예상 위치 미반영 오선택 (확정)<br>0.20 m·15° 제한 (원거리 한계)',
    'S10_R2': '규격 맞춤<br>누락 | 문턱 흔들림 5 % 누락 (1.4 % 미분류)<br>깊이 보정은 효과 없어 미채택',
    'S10_R3': '실제<br>D435i | 1 m 안 0/120, 깊이 13–20 mm 확정<br>다리 들어간 두 층 앞면 유력',
    'S10_BAND': '(없음)',
    'S11_NAME': '밑판 없는 팔레트 인식과 이송',
    'S11_HEAD': '밑판 없는 팔레트도 적재하도록 바꿨으나 다리형 선반 오인식이 남음',
    'S11_CAP1': '밑판 없는 팔레트 재관측 후 적재와 이송',
    'S11_TH': '항목 | 실패와 원인 | 조치와 남은 위험',
    'S11_R1': '초기 배제<br>방침 실패 | 음성 13/65 오검출 (20 %)<br>진입면 구분 불가 (확정) | 밑판 없는 팔레트도 적재 결정<br>밑판 띠 판정 제외 후 완주',
    'S11_R2': '선반 정면<br>오인식 | 밑판 띠 제외로 선반 진입면이<br>팔레트처럼 보임 | 앞 레일 선반 정면 판별 0/24<br>옆면 구조 검사 추가 대응',
    'S11_BAND': '(없음)',
    'S12_NAME': '운용 콘솔 관제 기능',
    'S12_HEAD': '상용 FMS 7종을 분석해 작업 대기열 · 상태 경보 · 실적 요약 구현',
    'S12_CAP1': '작업 대기열로 잔여 팔레트 일괄 등록과 재개 · 일시정지 제어',
    'S12_CAP2': '제어 연결 · 센서 · 위치 · 구동 허가 상태 감시와 이상 경보',
    'S12_CAP3': '임무 완료 · 실패 · 취소 건수와 팔레트별 처리 실적 요약',
    'S12_BAND': '(없음)',
    'S13_NAME': '실차 시스템 구성',
    'S13_HEAD': '메인보드 V1.0이 12·5·19 V 전원 공급, USB 명령 끊기면 정지',
    'S13_TH': '구성 | 장치 | 역할',
    'S13_R1': '전원 | 12 V 배터리 · 메인보드 전원부 | 모터 12 V · 보드 5 V · Jetson 19 V',
    'S13_R2': '상위 제어 | Jetson Orin Nano Super | 인식 · 위치 · 경로 (시뮬 SW 탑재)',
    'S13_R3': '하위 제어 | 메인보드 V1.0 (STM32H743 · USB) | 속도 · 조향 · 승강 제어, 두절 정지',
    'S13_BAND': '(없음)',
    'S14_NAME': '메인보드 V1.0 제작',
    'S14_HEAD': '릴레이 제어기를 대체할 메인보드 V1.0 제작 및 펌웨어 · 통신 검증',
    'S14_CAP1': '메인보드 V1.0 3D 조립 형상 (114.2 × 91.6 mm)',
    'S14_CAP2': '메인보드 V1.0과 Jetson 조립 실물',
    'S14_TH': '항목 | 내용',
    'S14_R1': '보드 구성 | STM32H743 · DRV8244 × 4 · 12/5/19 V 전원',
    'S14_R2': '부속 보드 | MT6701 · KTH7801 엔코더 · LVDS 변환 보드',
    'S14_R3': '조립 · 펌웨어 | 11월 24일 조립 완료, 펌웨어 탑재 · 검증 통과',
    'S14_R4': '통신 검증 | 30 s 연속 통신 누락 0 · 왕복 최대 9.14 ms',
    'S14_BAND': '(없음)',
    'S15_NAME': '실물 장비 연동 시험',
    'S15_HEAD': 'Jetson · STM32 · D435i 연동과 실시간 주기 안정성 확인',
    'S15_TH': '장비 | 확인 방법 | 결과',
    'S15_R1': 'STM32H743 ↔ Jetson | 600 s 연속 통신 시험 | 누락 0 · 왕복 최대 10.26 ms',
    'S15_R2': 'Jetson Orin Nano | 6코어 최대 부하 5분 (20 ms 주기) | 간격 최대 29.6 ms (기준 80 ms)',
    'S15_R3': 'RealSense D435i | Jetson 연결 후 2분 기록 | 자이로 400 Hz · 가속도 200 Hz',
    'S15_R4': 'RPLIDAR A2M12 | 차체 장착 후 Jetson 연결 | 원격조종 중 스캔을<br>운용 콘솔 장애물 지도로 표시',
    'S15_BAND': '(없음)',
    'S16_NAME': '모터 벤치 구동 시험',
    'S16_HEAD': '메인보드 V1.0으로 조향 위치 · 바퀴 고속 회전 · 4 A 전류 제한 검증',
    'S16_CAP1': '운용 콘솔의 모터 벤치 화면 (축 · 모드 설정 및 엔코더 · 전류 그래프)',
    'S16_TH': '시험 | 조건 | 결과',
    'S16_R1': '조향 위치 제어 | 0.5 회전 거리 정지 · 10 s 유지 (KTH7801) | 목표 2,048, 차단 2,055<br>유지 끝 오차 0 카운트',
    'S16_R2': '바퀴 고속 회전 | 듀티 1.0 · 무부하 12 V (MT6701) | 모터축 199.9 rev/s (바퀴 15.6 rad/s)',
    'S16_R3': '구속 전류 제한 | 위치 유지 중 축 구속 (4 A 제한) | 12.9 s 유지 · 고장 0 · 제자리 복귀',
    'S16_R4': '바퀴 속도 제어 | 엔코더 기반 PI 속도 제어 | 12월 2일 구현 후 시험 중',
    'S16_BAND': '(없음)',
    'S17_NAME': '3D 프린트 기구 부품',
    'S17_HEAD': '거치대 1종과 엔코더 부품 3종을 출력해 실차 첫 주행에 사용 (설계 렌더)',
    'S17_CAP1': '제어기 걸쇠 거치대와 80 mm 냉각 팬',
    'S17_CAP2': '모터 엔코더 마운트 (자석–칩 약 1 mm)',
    'S17_CAP3': '조향축 자석 캡 공차 시험품 3종',
    'S17_BAND': '(없음)',
    'S18_NAME': '개발 현황과 남은 일정',
    'S18_HEAD': '시뮬레이션 5종과 실차 첫 주행 완료, 다음은 실차 지도 작성과 운반 임무',
    'S18_TH': '시기 | 소프트웨어 | 하드웨어',
    'S18_R1': '10월 중순–11월 (완료) | 시연 4종 · 학습 인식 · 콘솔 관제 | 메인보드 제작 · 펌웨어 · 장비 연동',
    'S18_R2': '12월 초 (완료) | 컨베이어 0.13 m 집기·놓기 완주<br>실차 프로그램에 받침 집기 반영 | 차체 장착 · 첫 원격조종 주행<br>조향 영점·범위 측정',
    'S18_R3': '다음 단계 | 엔코더·LiDAR 실차 지도 작성<br>IMU 자이로 방향 보정 → 실차 운반 임무 | 조향 유격 보정 · 직진 틀어짐 측정<br>포크 높이 센서 연결',
    'S18_BAND': '(없음)',
    'S19_NAME': '확인 요청 사항',
    'S19_HEAD': '현장 우선 예외 상황과 시료 공유, 실제 지게차 적용 방향 확인 요청',
    'S19_TH': '항목 | 질문',
    'S19_R1': '현장 예외 상황 | 현장에서 가장 자주 만나는 비규격·파손 팔레트와 예외 상황은 무엇인가요?<br>그중 우선 대응할 대상을 골라 주실 수 있을까요?',
    'S19_R2': '시료·현장 자료 | 거리가 멀어 현장을 직접 방문하기 어려운데, 비규격 팔레트 실물이나 축소 시료<br>또는 3D 스캔, 포인트 클라우드, 사진과 치수를 보내 주실 수 있을까요?',
    'S19_R3': '실제 지게차 적용 | 앞 장의 범용 요소 중 회사 차량에 먼저 적용해 보고 싶은 것은 무엇인가요?',
    'S19_R4': '실차 시연 범위 | 실차 시연은 일자 배치처럼 단순한 시나리오부터 진행해도 될까요?',
    'S19_R5': '하역 구역 표지 | 하역 보정용 LiDAR 높이 표지를 실제 현장 하역 구역에 설치할 수 있을까요?',
    'S19_BAND': '(없음)',
    'S08_CH_TITLE': '연속 이송 하역 오차 분포 (82건 · 5 mm 구간)',
    'S08_CH_X': '하역 수평 거리 오차 (mm)',
    'S08_CH_Y': '하역 수 (건)',
    'S08_CH_LINE': '성공 판정선 80 mm',
    'S17_CAP4': '조향축 자석 위 엔코더 고정 타워',
    'SR_NAME': '받침 높이 집기·놓기',
    'SR_HEAD': '받침 높이 이송 실패 3건 수정, 스캔 재진입 튐과 승강 한계 남음',
    'SR_CAP': '0.13 m 받침 이송 (정답 위치 실행)',
    'SR_TH': '항목 | 실패와 원인 | 조치와 향후 과제',
    'SR_R1': 'SLAM 튐 | 반사점 부족 수용 (확정)<br>스캔 재진입 시 0.104 m 튐 | 150 미만 제외로 5회 완주<br>재진입 195 이상 제안 미적용',
    'SR_R2': '포크 처짐 | 처짐 과소 계산 (확정)<br>2 mm 허용 못 맞춰 정지 | 실측 처짐 모형 적용 (mm)<br>빈 포크 9.45, 적재 22.05',
    'SR_R3': '선반 출구 | 하역 뒤 출구 장애물 오판<br>경로 막혀 정지 (확정) | 출구 구간 장애물 판정 면제<br>2회 완주 (배치당 1회)',
    'SD_NAME': '실차 첫 원격조종 주행',
    'SD_HEAD': 'Wi-Fi 원격조종으로 실차 전·후진과 조향 확인, 초기 설정 4건 보정',
    'SD_CAP': '개발 차량의 Wi-Fi 원격조종 전후진과 선회',
    'SD_TH': '항목 | 첫 주행 | 조치',
    'SD_R1': '조향 영점·범위 | 센서 중심·끝 미측정 | 좌우 끝 실측 후 영점 설정<br>(센서 기준 ±30.3°)',
    'SD_R2': '바퀴 회전 방향 | 전진 명령 시 두 뒷바퀴가<br>서로 반대 방향으로 회전 | 오른쪽 바퀴 방향 설정 반전',
    'SD_R3': '출발 전류 | 최대 조향 출발 시 5.6 A<br>과전류 보호(5 A) 정지 | 메인보드 보호 한도 10 A로 상향<br>드라이버 칩 자체 보호 유지',
    'SD_R4': '무선 지연 | 입력 약 0.2 s 끊김에<br>유효 시간 0.3 s 초과 정지 | Jetson Wi-Fi 절전 해제<br>명령 유효 시간 1.0 s',
    'SD_NOTE': '콘솔은 미연결 부품 기능만 끄고 주행 (포크 미연결, 엔코더 정상)',
    'S05_R4': '근거리 재관측<br>11월 연속 (1회) | 앞면 평면 약 1° 기울어<br>포켓 끝 블록 누락 → 정지 | 정확도 저하로 수정 미채택<br>후속 59건 재검출로 종료 0',
    'S05_R5': '운반 주행<br>11월 연속 (1회) | S자 구간 조향 상한 포화,<br>경로 이탈 0.35 m 초과 | 후속 59건 중 발생,<br>원인 미확정',
    'SR_R4': '승강 한계 | 승강 상한 0.1355 m 한계<br>축소 0.37–0.39 m 미도달 | 질문 장에서 요구 높이 확인<br>실차는 높이 센서 뒤 시험',
    'S07_R4': '조향 응답<br>편차 | 좌조향 0.034 rad 부족 관측<br>추종 실패 원인은 미확정 | 실차 조향 응답 측정 후 보정<br>(현재 미해결, 향후 과제)',
    'S09_R4': '주행 위치<br>오차 | 최대 7.13 cm (셋째 하역 도착)<br>발생 원인 미확정 | 오도메트리 단독 0.55–0.82 m<br>보다 작으나 원인 규명 남음',
    'S10_R4': 'D435i<br>전용 보완 | 두 층 전용 형식으로 0.5 m 16/16<br>1.5 m 17–21/21, 실차 미적용',
    'S11_R3': '옆면 검사<br>한계 | 양옆 블록 줄·막힌 면 기준<br>막힌 선반 4종 72/72 거부 | 다리형 선반 72/72 통과<br>오인식 위험 미해결',
    'S11_R4': '검사 비용 | 옆면 주행 팔레트당 80 s·30 m<br>전환 11회, 완주 시간 +50 % | 요구 밖이고 막힌 선반 드물어<br>기본 비활성, 선택 기능 유지',
    'MQ_NAME': '중간 미팅 요청 사항 대응',
    'MQ_HEAD': '중간 미팅 요구 9건의 대응 현황과 실차 검증·미지원 향후 과제',
    'MQ_TH': '요청 사항 | 현재 대응 | 향후 과제',
    'MQ_R1': '긴 통로 작업 진입 | 10월 19일 시연 시나리오의 좁은 통로 랙 장면을<br>개발 차량 크기로 축소해 시뮬레이션 완주 | 전·후진 전환점 78회 중 7회 정지·재계획 발생<br>근본 원인 미확정, 실차 미시험',
    'MQ_R2': '비규격·파손 팔레트 | 파손·비규격 치수 팔레트는 인식만 평가<br>유형별 상세 결과는 뒤 장에서 설명 | 파손·비규격 팔레트 집기 미진행',
    'MQ_R3': '삽입·하역 오차<br>(5–10 cm) | 시뮬 하역 82건 중앙값 14.7, 최대 43.9 mm<br>리프트 시 포크 좌우 어긋남 중앙값 약 13–18 mm | 실차 정밀도 미측정',
    'MQ_R4': '포크 높이 제어<br>(1 cm 이내) | 작업마다 집는 면·놓는 면 높이 지정 기능<br>시뮬레이션 구현 (도달 허용 2 mm) | 실차 승강 모터와 높이 센서 미연결',
    'MQ_R5': '컨테이너 틸팅 | 미지원 (개발 차량 모델에 틸트 없음) | 개발 차량 지원 범위 밖',
    'MQ_R6': '여러 대 교통 제어 | 군집 제어 장에서 별도 설명 (팀원 담당) | 군집 제어 장 참조',
    'MQ_R7': '물리 비상정지 | 메인보드 비상정지 입력 없음<br>명령 두절·콘솔·조종기 정지와 주전원 차단 | 손이 닿는 외부 차단 스위치 추가 필요<br>주전원 스위치를 차체 밖으로 옮기는 안 권고',
    'MQ_R8': '작업자·장애물<br>상호작용 | 운반 중 1.3 m 정지 상자를 LiDAR로 감지<br>정지 후 새 경로로 재개 (5회 완주, 접촉 0) | 사람 전용 인식 없음, 움직이는 사람·차량과<br>LiDAR 높이(1.05 m) 미만 물체 미대응',
    'MQ_R9': '현장 자료 공유 | 공유받은 시연 시나리오 문서 기반으로<br>시뮬레이션 시나리오 5종 구현 | 현장 영상·3D 포인트 클라우드·센서 미수령<br>마지막 확인 요청 장에서 재요청',
    'NS_NAME': '비규격 팔레트·비정형 상황',
    'NS_HEAD': '비규격·파손은 인식 평가 단계이며 집기와 비정형 장애물 대응이 향후 과제',
    'NS_CAP': '개발 차량 동봉 플라스틱 팔레트',
    'NS_TH': '유형 | 현재 대응 | 실패와 원인',
    'NS_R1': '규격 2종<br>EPAL 6·T11 | 두 형상 모두 인식<br>얕은 T11 시험품 7/7 완주 | 단일 간격 불가 (여유 36<66 mm)<br>깊은 T11 0/6, 삽입 제한·원인 미확정',
    'NS_R2': '다수 팔레트<br>나란히·앞뒤 | 다중 프레임 추적으로 중복 0<br>나란한 배치 17회 중 15회 완주 | 앞뒤 T11 42장면 중 37 놓침<br>잡음 없어도 35 놓침, 원인 미확정',
    'NS_R3': '쌓인 팔레트 | 층별 인식과 후보 출력까지만 구현 | 지정 층 집기 미구현<br>다음 설계 단계로 보류',
    'NS_R4': '일부 파손<br>(상판·블록) | 인식만 평가, 파손 집기 미진행<br>거부 없이 집는 것이 목표 | 42장면 중 놓침 13–14건<br>위험 자세 추정 10–13건',
    'NS_R5': '비규격 치수 | 치수 추정 인식만 평가<br>원거리 집기 차단으로 위험 자세 0 | 135장면 중 79건 놓침<br>비규격 팔레트 집기 미진행',
    'NS_R6': '동봉 소형<br>실물 팔레트 | 전용 형식으로 1.5 m에서 인식<br>실제 D435i 영상으로 평가 | 1 m 내 0건 (단차로 흩어짐 >10 mm)<br>포크 여유 45<66 mm로 집기 보류',
    'NS_R7': '운반 중<br>비정형 장애물 | 정지 상자 출현은 정지·재계획 완주 | 장애물 깜빡임 경로 없음 2회(접촉 0)<br>움직이는 사람·LiDAR 아래 미대응',
    'RF_NAME': '실제 지게차 적용 범위',
    'RF_HEAD': '상위 SW는 실제 지게차 적용 가능, 틸트·사이드시프트·하중 감지는 미지원',
    'RF_TH': '구성 요소 | 구분 | 개발 차량 종속 부분 | 실제 지게차 적용 시 할 일',
    'RF_R1': '경로 계획<br>(Hybrid A*) | 범용 | 축간 0.66 m·조향 15°·외곽은 설정 분리<br>앞바퀴 조향·뒷바퀴 기준점 모델 가정 | 실제 지게차 치수·조향각을 설정에 반영<br>뒷바퀴 조향 운동 모델 추가·검증 (미구현)',
    'RF_R2': '경로 추종·<br>도킹·삽입 | 범용<br>(조정 필요) | 추종 이득·조향 속도는 시뮬 값 (미실측)<br>삽입 깊이는 차량·팔레트 치수에서 계산 | 실차 조향 응답 실측 후 추종 이득 재조정<br>실제 포크 길이와 캐리지 위치 입력',
    'RF_R3': 'LiDAR SLAM<br>위치 추정 | 범용 | RPLIDAR A2M12·장착 높이 1.05 m<br>작은 현장용 매개변수 잠정값 사용 | 넓은 현장용 매개변수 재조정·장착 실측<br>시간 동기 실측, LiDAR 아래 장애물 대책',
    'RF_R4': '팔레트 인식<br>(기하+학습) | 범용 구조 | D435i 640×480·실측 잡음·Isaac 학습<br>양방향 스트링거·개구 3개 이상 미지원 | 새 카메라 내부 파라미터·잡음·팔레트 실측<br>실제 팔레트·새 카메라 영상으로 재학습',
    'RF_R5': '오도메트리·<br>IMU 보정 | 일부 범용 | 바퀴·조향 엔코더 모형 전용 (헛돎·유격)<br>D435i 자이로(200 Hz) 편향 보정 개발 중 | 실제 지게차의 바퀴 속도·조향각 신호 연결<br>IMU 보정 유지 또는 차량 IMU 사용',
    'RF_R6': '운용 콘솔·<br>임무 관리 | 범용 | 웹 소켓으로 차량과 분리, 시뮬·실차 공용<br>개발 차량 하드웨어 종속 없음 | 다대 관제·WMS·VDA 5050 연동 미지원<br>금지·감속 구역·배터리·권한도 미지원',
    'RF_R7': '메인보드·<br>펌웨어 | 개발 차량 전용<br>(적용 불가) | STM32H743·DRV8244·USB 자체 규격<br>속도·조향·승강 명령과 엔코더·고장 보고 | 실제 지게차 제어기(CAN 등) 연동용<br>속도·조향·승강 명령 변환부 신규 구현',
    'S13_R4': '센서 | RealSense D435i (깊이 · 내장 IMU)<br>RPLIDAR A2M12 (2D LiDAR) | 팔레트 인식 · LiDAR 위치 추정<br>IMU 자이로로 방향 보정',
    'S19_R6': '컨베이어 높이 | 시연용 컨베이어의 실제 높이는 얼마인가요?<br>개발 차량 승강 상한(약 0.13 m)에 맞춰 축소해 진행해도 될까요?',
    'S19_R7': '후속 협력 방향 | 과제 종료 이후의 후속 협력 방향을 논의할 수 있을까요?',
    'MQ_BAND': '(없음)',
    'NS_BAND': '(없음)',
    'RF_BAND': '(없음)',
}





slides = []

ROBOT = 'lightminn/forklift main'
V = f'{ROBOT} docs/validation'
CTS = f'{V}/2026-11-06-ct-status-survey.md (+ missions.csv)'
SLAC = f'{V}/2026-11-30-slam-loc-accuracy.md'
ROM = f'{V}/2026-11-16-reloc-observe-move.md'
BDS = f'{V}/2026-11-19-bottom-deck-structure-isaac.md'
ARRIVE = f'{V}/2026-11-24-arrival-day.md'
BENCH = f'{V}/2026-11-30-bench-console-real-board.md'
HWDAY = f'{V}/2026-11-17-hw-day.md'
ACS = f'{V}/2026-11-16-aisle-short-cusp-arc.md'
LEAD = '총괄 기록 (forklift-main 세션 상태 기록, 로컬)'
W08, W09, W11, W12 = ('이 저장소 week-08 (8주차)', '이 저장소 week-09 (9주차)', '이 저장소 week-11 (11주차)',
                      '이 저장소 week-12 (12주차)')
RENDER = 'ws1 /home/projects/forklift/test_runs/deck14_3c8cdc79/ (Isaac 묶음 잡 23495, 스냅숏 deck14_3c8cdc79 = main 3c8cdc79)'

# Isaac overlay colours. Live and survey renders (weeks 9-11, t03/t04/r02/l06): pale lines; riib transport renders
# (s07 and this week's dk renders): src/forklift_core/mission/core.py show_path colours.
PATHS = (('line', '#8fd0dc', '접근 경로'), ('line', '#e8dc78', '운반 경로'), ('line', '#cdb6dd', '복귀 경로'),
         ('ring', '#33ef63', '하역 위치'))
C_APPROACH, C_TRANSPORT, C_RETURN, C_DROP, C_OBSERVE = '#0d73ff', '#ffa60a', '#8c33d9', '#22e022', '#33cccc'
MAP_GREEN, MAP_BLUE, MAP_RED = '#22a050', '#2f74c0', '#d64541'
# Legend wording reused from the user-reviewed decks (week 11 PATHS; week 12 S06/S07 legends, agy-written).
LEG = {'top': '기존 경로', 'bottom': '개선 경로', 'map_green': '제자리에서 스스로 찾음', 'map_blue': '앞뒤로 움직여 찾음',
       'map_red': '못 찾아 사람이 골라 줌'}


def T(k):
    return TXT[k]


def cells(k):
    return tuple(c.strip() for c in TXT[k].split(' | '))


def rows(prefix, n):
    return [cells(f'{prefix}_R{i}') for i in range(1, n + 1) if f'{prefix}_R{i}' in TXT]


def band(k):
    v = TXT.get(k, '(없음)').strip()
    return '' if v in ('(없음)', '없음', '') else f'<div class="takeaway">{v}</div>'


def add(label, title, seconds, body, notes, sources, foot, section=None):
    slides.append(dict(label=label, title=title, seconds=seconds, body=body, notes=notes, sources=sources,
                       foot=foot, section=section))


def img(src, alt, cap=None, cls='shot'):
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return (f'<figure class="{cls}"><img class="media" src="assets/{src}" '
            f'alt="{escape(alt, quote=True)}">{c}</figure>')


def video(src, alt, cap=None, cls='shot'):
    poster = src.rsplit('.', 1)[0] + '_poster.jpg'
    pa = f' poster="assets/{poster}"' if (ROOT / 'assets' / poster).exists() else ''
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return (f'<figure class="{cls}"><video class="media" src="assets/{src}"{pa} autoplay loop muted playsinline '
            f'aria-label="{escape(alt, quote=True)}"></video>{c}</figure>')


def lgd(*items):
    """Legend: (kind, colour, text), kind line / ring / dash / dot."""
    out = []
    for kind, colour, text in items:
        cls = {'ring': 'sw ring', 'dash': 'sw dash', 'dot': 'sw dt'}.get(kind, 'sw ln')
        style = f'border-color:{colour}' if kind in ('ring', 'dash') else f'background:{colour}'
        out.append(f'<span class="lg"><span class="{cls}" style="{style}"></span>{text}</span>')
    return f'<div class="lgd7">{"".join(out)}</div>'


def table(head, body_rows, cls='comparison h7'):
    h = ''.join(f'<th>{x}</th>' for x in head)
    body = ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in body_rows)
    return f'<table class="{cls}"><tr>{h}</tr>{body}</table>'


def thumb_table(head, body_rows, thumbs, cls):
    """A table whose rows start with a small picture (or an empty grey cell)."""
    h = '<th class="tcol"></th>' + ''.join(f'<th>{x}</th>' for x in head)
    out = []
    for r, (src, alt) in zip(body_rows, thumbs):
        pic = (f'<img src="assets/{src}" alt="{escape(alt, quote=True)}">' if src
               else '<span class="tnone" aria-hidden="true"></span>')
        out.append(f'<tr><td class="tcol">{pic}</td>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>')
    return f'<table class="comparison h7 {cls}"><tr>{h}</tr>{"".join(out)}</table>'


# delivery error of the 82 done missions of the continuous-transport survey (missions.csv delivery_error, 5 mm bins)
DELIVERY_BINS = (14, 13, 16, 13, 8, 6, 5, 2, 5)


def delivery_chart():
    W, H, left, base, top = 640, 300, 56, 236, 22
    xmax = 80.0
    sx = (W - left - 24) / xmax
    ymax = 18
    sy = (base - top) / ymax
    p = []
    for y in (5, 10, 15):
        yy = base - y * sy
        p.append(f'<line x1="{left}" y1="{yy:.1f}" x2="{W - 24}" y2="{yy:.1f}" stroke="#e3e7ec" stroke-width="1"/>'
                 f'<text x="{left - 10}" y="{yy + 5:.1f}" text-anchor="end" font-size="15" fill="#5d6670">{y}</text>')
    for i, n in enumerate(DELIVERY_BINS):
        x = left + i * 5 * sx + 1
        h = n * sy
        p.append(f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{5 * sx - 2:.1f}" height="{h:.1f}" rx="3" fill="#2f74c0">'
                 f'<title>{i * 5}–{i * 5 + 5} mm: {n}건</title></rect>')
    p.append(f'<line x1="{left}" y1="{base}" x2="{W - 24}" y2="{base}" stroke="#8c97a3" stroke-width="2"/>')
    for x in range(0, 81, 10):
        xx = left + x * sx
        p.append(f'<text x="{xx:.1f}" y="{base + 22}" text-anchor="middle" font-size="15" fill="#5d6670">{x}</text>')
    xl = left + 80 * sx
    p.append(f'<line x1="{xl:.1f}" y1="{top - 6}" x2="{xl:.1f}" y2="{base}" stroke="#d64541" stroke-width="2" stroke-dasharray="6 5"/>'
             f'<text x="{xl - 8:.1f}" y="{top + 12}" text-anchor="end" font-size="16" fill="#1b1f24">{T("S08_CH_LINE")}</text>'
             f'<text x="{(left + W - 24) / 2:.1f}" y="{base + 48}" text-anchor="middle" font-size="16" fill="#3c4650">{T("S08_CH_X")}</text>'
             f'<text x="{left - 40}" y="{top - 6}" font-size="16" fill="#3c4650">{T("S08_CH_Y")}</text>')
    aria = '하역 오차 분포 막대그래프, 5 mm 구간별 건수: ' + ', '.join(
        f'{i * 5}–{i * 5 + 5} mm {n}건' for i, n in enumerate(DELIVERY_BINS)) + '. 80 mm 판정선은 모든 막대보다 오른쪽'
    return (f'<svg class="diagram dl14" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(aria, quote=True)}">'
            f'<g font-family="var(--uos-font)">{"".join(p)}</g></svg>')



# ----------------------------------------------------------------- cover
add('리보틱스 2차 미팅', T('S01_TITLE').replace('\\n', '\n'), 20, '',
    """안녕하십니까. 자율 지게차 개발 진행 상황을 발표할 김광민이라고 합니다. 오늘은 10월 14일 중간 미팅 이후 진행한 내용 가운데 중요한 것만 골라, 시뮬레이션에서 만든 소프트웨어와 그것을 실제 차량으로 옮기는 하드웨어 순서로 말씀드리고, 마지막에 몇 가지를 여쭙겠습니다. (전환)""",
    [('docs/references/quest.txt (과제 문서)', '과제: 주변 장애물을 고려한 최적의 팔레트 핸들링 경로 생성 및 제어'),
     ('이 저장소 week-07-1', '중간 미팅(2026-10-14) 덱 — 분량 · 구성 기준')],
    '2차 미팅')

# ----------------------------------------------------------------- summary
add(T('S02_NAME'), T('S02_NAME'), 70, f"""
<h2 class="headline">{T('S02_HEAD')}</h2>
{thumb_table(cells('S02_TH'), rows('S02', 5), [('th_aisle.jpg', '좁은 통로 rack 장면 상부 시점'), ('th_line.jpg', '일자 배치 연속 이송 장면 상부 시점'), ('th_recog.jpg', '지게차 카메라에 보이는 여러 팔레트'), ('th_map.jpg', '홀 지도 위 출발 위치 점, 오른쪽 아래에 빨간 점'), ('th_truck.jpg', '실내 바닥의 개발 차량, 뒤에서 본 모습')], 'sum14')}
{band('S02_BAND')}
""",
    """먼저 중간 미팅 이후 지금 상태와, 항목마다 아직 남은 실패를 한 장으로 정리했습니다. 시뮬레이션에서는 시연 시나리오 다섯 가지를 모두 자율로 마쳤지만, 좁은 통로의 전·후진 전환점 재계획, 연속 이송 중 근거리 재관측 정지와 운반 경로 이탈이 한 번씩 남아 있습니다. 인식은 실제 D435i 영상의 1미터 안에서 팔레트를 못 찾는 문제가 있어 전용 형식으로 보완하고 있고, 다리형 선반을 팔레트로 받아들일 위험도 남아 있습니다. 위치 추정은 같은 모양 선반 칸이 반복되는 구역에서 시작 위치를 스스로 찾지 못해 운용자가 지정하는 방식으로 보완했습니다. 하드웨어는 차체에 장착해 첫 원격조종 주행까지 했습니다. 이후 장들은 성공 횟수보다, 실패한 경우가 왜 실패했고 어떻게 고쳤거나 고칠 계획인지를 중심으로 말씀드리겠습니다. (전환)""",
    [('이 저장소 week-07-1', '중간 미팅 때 상태(01 장 표)'), (CTS, '연속 이송'), (BDS, '밑판 구조 검사'), (ARRIVE, '메인보드 V1.0 제작 · 첫 굽기'),
     ('썸네일', '뒤 장 영상 · 그림의 한 프레임을 자름(th_*.jpg)')],
    '표: 중간 미팅 때와 지금, 썸네일은 뒤 장의 영상 · 그림', '요약')

# ----------------------------------------------------------------- midterm requests
add(T('MQ_NAME'), T('MQ_NAME'), 110, f"""
<h2 class="headline">{T('MQ_HEAD')}</h2>
{table(cells('MQ_TH'), rows('MQ', 9), 'comparison h7 mq16')}
{band('MQ_BAND')}
""",
    """중간 미팅 때 말씀해 주신 현장 요구와 질문에 지금 어떻게 대응하고 있는지 먼저 정리했습니다. 긴 통로 진입은 보내 주신 시연 시나리오의 좁은 통로 장면으로 시뮬레이션에서 완주했지만, 전·후진 전환점 재계획이 남아 있고 실차로는 아직 해 보지 못했습니다. 비규격이나 파손 팔레트는 인식까지만 평가했고 집는 것은 아직입니다. 종류별 결과는 인식 장들 뒤에서 따로 말씀드리겠습니다. 허용 오차 5에서 10센티미터에 대해서는 시뮬레이션 하역 82건의 중앙값이 14.7밀리미터, 최대 43.9밀리미터였고, 실차 정밀도는 아직 재지 못했습니다. 포크 높이는 작업마다 집는 면과 놓는 면 높이를 받아 맞추는 기능을 만들었지만, 실차는 승강 모터와 높이 센서를 아직 연결하지 않았습니다. 틸팅은 지원하지 않습니다. 여러 대 교통 제어는 뒤의 군집 제어 장에서 설명드립니다. 물리 비상정지는 지금 메인보드에 비상정지 입력이 없어서, 명령이 끊기거나 콘솔·조종기에서 멈추면 서고 마지막에는 주전원을 내리는 방식입니다. 손이 닿는 외부 차단 스위치가 아직 남은 과제입니다. 장애물은 운반 중 새로 나타난 상자를 LiDAR로 보고 멈춘 뒤 다른 길로 가지만, 움직이는 사람이나 LiDAR보다 낮은 물체는 아직 다루지 못합니다. 현장 자료는 시연 시나리오 문서를 받아 다섯 가지 시나리오를 만들었고, 현장 영상과 포인트 클라우드는 마지막 장에서 다시 부탁드리려 합니다. (전환)""",
    [('중간 미팅 기록 (로컬 전용, 공개 저장소에 옮기지 않음)', '회사 요청 사항 목록만 옮김 — 긴 통로 · 비규격/파손 팔레트 · 허용 오차 5–10 cm · 포크 높이 1 cm · 틸팅 · 다대 교통 · 물리 비상정지 · 작업자 상호작용 · 현장 자료'),
     (f'{ROBOT} docs/validation/2026-11-16-aisle-short-cusp-arc.md', '좁은 통로 전환점 판정 78 중 7 실패, 짧은 곡선 비용 → 재계획 16→8'),
     (f'{ROBOT} docs/validation/2026-11-15-baseline-fragility-summary.md', '들어 올릴 때 횡 어긋남 중앙값 약 13–18 mm'),
     (f'{ROBOT} docs/plans/2026-12-03-lift-height-surfaces.md · {V}/2026-12-04-lift-height-a2b2-isaac.md', '작업별 집는 · 놓는 면 높이, 도달 허용 2 mm'),
     (f'{ROBOT} docs/design/2026-09-10-product-forklift-model.md', '틸트 · 사이드시프트는 모델에 넣지 않음'),
     (f'{V}/2026-11-18-estop-waiver-record.md · {ROBOT} docs/plans/2026-11-11-sim-to-real-bringup.md', 'V1.0 비상정지 입력 없음 — 명령 시한 · 링크 두절 · DISARM · 콘솔 STOP · 조종기 놓기, 최후 주전원; 주전원 스위치 차체 밖 이전 권고'),
     (f'{ROBOT} docs/plans/2026-10-04-lidar-obstacle-map.md', '운반 중 1.3 m 상자 출현 정지 · 재계획 5/5, 금지 접촉 0'),
     ('docs/references/20261019 시연 시나리오 PDF (로컬)', '회사가 보낸 시연 시나리오 5종(2026-10-19); 현장 영상 · 포인트 클라우드 · 센서는 받은 기록 없음')],
    '표: 중간 미팅 요청 사항과 현재 대응', '요약')

# ----------------------------------------------------------------- whole mission
add(T('S03_NAME'), T('S03_NAME'), 60, f"""
<h2 class="headline">{T('S03_HEAD')}</h2>
<div class="ms14 grow">
{video('r02_reloc.mp4', '위에서 본 공장 홀. 아무 곳에 놓인 지게차가 잠시 서 있다가 위쪽 팔레트로 가서 집은 뒤 아래쪽 하역 칸에 내려놓음', T('S03_CAP1'), 'shot ms14a')}
{video('t03_queue.mp4', '위에서 본 일자 배치 장면. 왼쪽 흰 구역의 팔레트 세 개를 하나씩 집어 오른쪽 하역 칸의 초록 원 자리에 차례로 내려놓음', T('S03_CAP2'), 'shot ms14b')}
<div class="stack ms14r">
{table(cells('S03_TH'), rows('S03', 2), 'comparison h7 flow14')}
{lgd(*PATHS)}
</div>
</div>
{band('S03_BAND')}
""",
    """운반 임무 전체를 먼저 보여 드리겠습니다. 왼쪽 영상은 위치를 알려 주지 않은 채 지게차를 켠 장면입니다. 지게차가 LiDAR로 본 주변을 미리 만든 지도에 맞춰 자기 위치를 스스로 찾고 출발합니다. 오른쪽 영상은 일자로 놓인 팔레트 세 개를 하역 구역으로 차례로 옮기는 장면입니다. 한 팔레트를 하역하면 사람이 다시 지시하지 않아도 다음 팔레트로 갑니다. 세 개를 옮기고 출발점으로 돌아오기까지 사람이 손대지 않았고, 시뮬레이션 시간으로 466초 걸렸습니다. 차량 모델은 팀이 실제 차체를 재서 만든 것입니다. (전환)""",
    [(W11, '02 장 r02_reloc(잡 17491 d11_reloc_auto, 위치 확정 뒤 P-1:D-1 done) · 03 장 t03_queue(잡 17491 d11_queue_line, 세 임무 done, 시뮬 466 s) — 출처 · 편집은 week-11 SOURCES.md'),
     (CTS, '연속 이송 흐름(preparing → observe → approach → insert → lift → transport → lower → withdraw → return_home)')],
    '영상: Isaac Sim 탑뷰 (11주차 렌더 재사용)', '요약')

# ----------------------------------------------------------------- five scenarios
add(T('S04_NAME'), T('S04_NAME'), 70, f"""
<h2 class="headline">{T('S04_HEAD')}</h2>
{thumb_table(cells('S04_TH'), rows('S04', 5), [('th_aisle.jpg', '좁은 통로 rack 장면'), ('th_conveyor.jpg', '0.13 m 받침 집기 장면'), ('th_line.jpg', '일자 배치 장면'), ('th_random.jpg', '랜덤 배치 장면'), ('th_trailer.jpg', '트레일러 장면')], 'sc14')}
{band('S04_BAND')}
""",
    """미팅 뒤에 보내 주신 시연 시나리오 다섯 가지입니다. 환경은 개발 차량 크기 비율로 줄였고 다섯 가지 모두 Isaac에서 인식부터 하역까지 자율로 마쳤습니다. 여기서는 시나리오마다 실패했던 점과 그 원인, 조치를 보여 드립니다. 좁은 통로는 전·후진 전환점에 도착할 때 방향 오차가 허용치를 넘어 멈추고 다시 계획하는 경우가 일흔여덟 번 중 일곱 번 있었고, 모두 전환 직전의 짧은 곡선 구간이었습니다. 컨베이어는 하역지로 도는 동안 LiDAR에 먼 벽 하나만 보여 반사점이 거의 없는 스캔을 SLAM이 받아들였고, 위치가 30에서 40센티미터 튀어 세 번 모두 실패했습니다. 반사점이 적은 스캔을 거르게 한 뒤 다섯 번 모두 마쳤습니다. 일자와 랜덤 배치는 다음 장에서, 트레일러는 꺼낸 직후 곧게 후진해 입구를 빠져나오게 해서 해결했습니다. (전환)""",
    [(W08, '리보틱스 시연 시나리오 5종 · 축척 0.52 / 0.56'), ('총괄 기록 (forklift-main, 2026-12-03)', '컨베이어: 작업별 승강 높이(높은 면 집기 · 놓기) 개발 중, 축소 높이 0.14 m 로 시험 예정 — 높이 한계로 불가라는 이전 결론은 철회'),
     (CTS, '일자 · 랜덤 배치 연속 이송'), (W11, '트레일러 5/5'), (W12, '좁은 통로 무작위 배치 10가지 완주(순응 타이어 적용 뒤)'),
     (f'{V}/2026-11-15-aisle-cusp-heading.md', '운반 cusp 판정 78 중 7 실패(요 0.053–0.093 rad > 0.05), 7/7 짧은 곡선 다리 0.25–0.54 m, 근본 원인 미확인'),
     (f'{V}/2026-12-05-conveyor-sparse-scan-gate.md', '배달 회전 중 유효 반사점 8–29/1600, 보정 0.30–0.41 m 점프 → 키프레임 150 미만 제외, Isaac 0/5 → 5/5(스냅숏 다름)')],
    '표: 리보틱스 시연 시나리오별 결과 (Isaac 시뮬레이션), 썸네일은 뒤 장 영상의 한 프레임', '소프트웨어')

# ----------------------------------------------------------------- continuous transport
add(T('S05_NAME'), T('S05_NAME'), 85, f"""
<h2 class="headline">{T('S05_HEAD')}</h2>
<div class="vt14 fl16 grow">
{video('l06_prebuilt_map.mp4', '위에서 본 랜덤 배치 장면. 왼쪽 적재 구역에 흩어진 팔레트 세 개를 차례로 집어 오른쪽 하역 구역의 세 칸에 내려놓음', None, 'shot vt14v')}
<div class="stack vt14r">
{table(cells('S05_TH'), rows('S05', 5), 'comparison h7 flt16')}
{lgd(*PATHS)}
</div>
</div>
{band('S05_BAND')}
""",
    """연속 이송에서 실패한 경우입니다. 위 세 줄은 중간 미팅 무렵 팔레트 하나씩 옮기던 때의 실패입니다. 삽입 직전에 가까이서 다시 볼 때 밑판 높이의 깊이 점이 적거나 포켓 개구를 못 찾아 두 번 멈췄고, 지금은 원거리에서 이미 확인한 팔레트면 밑판 높이를 빼고 다시 검출합니다. 랜덤 배치에서는 뒤 팔레트와 겹쳐 보여 삽입 직선이 최대 9.8센티미터 어긋났고, 하역 오차가 판정선 8센티미터를 넘은 경우도 두 번 있었습니다. 아래 두 줄은 지금 세 개를 이어서 옮기는 시험에서 남은 실패입니다. 하나는 둘째 팔레트를 가까이서 다시 볼 때 앞면 평면을 약 1도 기울게 맞춰 포켓 끝 블록이 빠진 경우입니다. 같은 영상으로 다시 계산하면 이백 번 중 백구십여섯 번은 정상이라 드문 민감성으로 보고 있고, 평면 맞춤을 바꾸는 수정 세 가지는 다른 영상의 정확도를 떨어뜨려 넣지 않았습니다. 이후 쉰아홉 번의 임무에서는 이 원인으로 끝난 경우가 없었습니다. 다른 하나는 운반 중 S자 경로에서 조향 명령이 상한에 붙은 채 경로를 0.35미터 넘게 벗어난 경우로, 원인은 아직 확정하지 못했습니다. (전환)""",
    [(CTS, '운영 팔 O6 · O0 각 4 세션(line_m · random_m × seed 0 · 1): O0 4/4, O6 3/4 세 임무 완주, 남은 실패 O6 random_m s0 근접 캡처; 팔을 합친 비율은 쓰지 않음(문서 규칙) — 화면은 11주차 03 장과 같은 집계'),
     (W08, '중간 미팅 무렵 riib 장면 팔레트 하나 임무: 일자 2/5, 랜덤 1/4'),
     (W09, '영상 l06_prebuilt_map(미리 만든 지도 위 random_m 세 임무) — 출처 · 편집은 week-09 SOURCES.md'),
     (f'{V}/2026-11-06-near-capture-plane-refit.md', '평면 맞춤 수정 세 팔(정제 반복 · RANSAC 400 · 둘 다) 모두 불채택 — 실패 프레임은 구했으나 다른 프레임 정확도 저하'),
     (f'{V}/2026-11-07-near-capture-frequency.md', '운용 설정 20 세션 · 시작 임무 59: 근접 종결 0/59(같은 P-5 사유 1건은 면제 재검출로 구제), 다른 실패 1 = 운반 cross_track 0.35 m 초과, 원인 미확정'),
     (W08, '10-20 단일 이송 실패 원인: 근접 캡처 실패 2(아래판 증거 4 < 15 · no_opening_pattern), 근접 직선 수용 실패 2(횡 6.7 · 9.8 cm, 3.8 · 6.0°), 하역 9.8 · 9.5 cm — week-08 SOURCES.md 실행표')],
    '영상: Isaac Sim 탑뷰 (9주차 렌더 재사용)', '소프트웨어')

# ----------------------------------------------------------------- trailer
add(T('S06_NAME'), T('S06_NAME'), 40, f"""
<h2 class="headline">{T('S06_HEAD')}</h2>
<div class="vt14 grow">
{video('t04_trailer.mp4', '위에서 본 트레일러 장면. 위쪽 트레일러 안의 팔레트를 집어 후진으로 입구를 빠져나온 뒤 오른쪽 아래 하역 칸에 내려놓음', None, 'shot vt14v tr14')}
<div class="stack vt14r">
{table(cells('S06_TH'), rows('S06', 3), 'comparison h7 tr14t')}
{lgd(*PATHS)}
</div>
</div>
{band('S06_BAND')}
""",
    """트레일러 장면입니다. 좌우가 벽으로 막힌 트레일러 안에 팔레트가 한 줄로 실려 있습니다. 처음에는 팔레트를 꺼낸 뒤 실은 화물이 입구 안에서 돌면서 벽 쪽 금지 영역에 걸려 운반 중에 멈췄습니다. 그래서 꺼낸 직후에는 운반 경로를 계획하기 전에 먼저 곧게 후진해 입구를 빠져나오게 했습니다. 지금은 다섯 번 모두 꺼내서 입구를 빠져나와 하역까지 마칩니다. (전환)""",
    [(W11, '04 장: trailer 5/5(rx_6e6d8e1c), 영상 t04_trailer — 출처 · 편집은 week-11 SOURCES.md'),
     (f'{ROBOT} PR #91 (ec4bece)', '꺼낸 뒤 운반 계획 앞 직진 후진 Δ 0.35 m(--exit-clearance-m 0.30)')],
    '영상: Isaac Sim 탑뷰 (11주차 렌더 재사용, 4배속)', '소프트웨어')

# ----------------------------------------------------------------- narrow aisle
add(T('S07_NAME'), T('S07_NAME'), 80, f"""
<h2 class="headline">{T('S07_HEAD')}</h2>
<div class="cu12 cu14 grow">
<figure class="shot vw12"><div class="vbox12"><video class="media" src="assets/s07_cusp.mp4" poster="assets/s07_cusp_poster.jpg" autoplay loop muted playsinline aria-label="좁은 통로 장면을 위에서 본 두 영상. 위는 개선 전 계획으로 팔레트를 꺼낸 직후 짧은 곡선에서 앞뒤로 여러 번 움직이며 다시 계획함. 아래는 개선한 계획으로 더 긴 곡선으로 빠져나와 한 번에 운반함"></video>
<span class="vl12 top">{LEG['top']}</span><span class="vl12 bot">{LEG['bottom']}</span></div></figure>
<div class="stack cu12r">
{table(cells('S07_TH'), rows('S07', 4), 'comparison h7 ct12')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}
</div>
</div>
{band('S07_BAND')}
""",
    """좁은 통로 rack 장면입니다. 개발 차량은 조향각이 약 15도라 회전 반경이 커서, 좁은 통로에서는 전진과 후진을 여러 번 바꿉니다. 이때 전환점에 도착하면서 방향 오차가 허용치 0.05라디안을 넘어 멈추고 다시 계획하는 경우가 일흔여덟 번 중 일곱 번 있었습니다. 일곱 번 모두 전환 직전 길이 0.25에서 0.54미터의 짧은 곡선이었지만, 짧은 곡선을 무사히 지난 경우도 있어 근본 원인은 확정하지 못했습니다. 그래서 전환 직전 0.6미터보다 짧은 곡선에 비용을 더했고, 짧은 곡선은 90개에서 18개로, 운반 중 재계획은 16번에서 8번으로 줄었습니다. 최소 길이를 아예 강제하는 안은 다른 경로가 없는 배치에서 계획 자체가 실패해 쓰지 않았습니다. 열 가지 배치 중 한 번은 운반 중 경로 추종에 실패했는데, 경로 여유 부족과 차체 응답이 섞인 경우였습니다. 차체 모형의 왼쪽 조향이 명령보다 약간 덜 꺾이는 것도 확인했지만 이 실패의 원인으로 확정하지는 않았고, 실차의 조향 응답을 측정한 뒤 보정할 계획입니다. (전환)""",
    [(ACS, '2 절: aisle_rack seed 0–9, 결정 모드; 짧은 곡선 cusp 다리 90 → 18, 운반 재계획 16 → 8, 완주 9 = 9(순응 타이어 전); aisle_rack 한정 기본 켬(#566)'),
     (W12, '07 장: 순응 타이어 적용 지금 기본 설정 10/10 완주(잡 19892 · 19898), 영상 s07_cusp — 출처 · 편집은 week-12 SOURCES.md'),
     (f'{V}/2026-11-15-aisle-cusp-heading.md', 'cusp 판정 78 중 7 실패, 요 0.053–0.093 rad, 짧은 곡선 다리 통과도 37 — 근본 원인 미확인'),
     (f'{ROBOT} docs/plans/2026-11-16-aisle-short-cusp-arc.md', '최소 길이 강제안은 다른 경로가 없으면 계획 실패라 기각'),
     (f'{V}/2026-11-14-transport-departure.md', '왼쪽 조향이 포화 명령보다 0.034 rad 덜 꺾임(이 실패에 대해 확인한 것은 아님)')],
    '영상: Isaac Sim 탑뷰 (12주차 렌더 재사용, 8배속), 위 개선 전 · 아래 개선 후', '소프트웨어')

# ----------------------------------------------------------------- raised surfaces (added 2026-12-09)
add(T('SR_NAME'), T('SR_NAME'), 90, f"""
<h2 class="headline">{T('SR_HEAD')}</h2>
<div class="vt14 rs16 fl16 grow">
{video('s06_raised.mp4', 'Isaac Sim 렌더. 지게차 뒤를 따라가는 시점에서 초록 받침 위의 팔레트를 포크를 올려 집고, 운반해 다른 초록 받침 위에 내려놓는 장면. 파랑 접근 경로, 주황 운반 경로, 초록 고리 하역 위치', T('SR_CAP'), 'shot vt14v rs16v')}
<div class="stack vt14r">
{table(cells('SR_TH'), rows('SR', 4), 'comparison h7 flt16')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}
</div>
</div>
""",
    """컨베이어 시나리오에 필요한 받침 높이 작업입니다. 작업마다 집는 면과 놓는 면의 높이를 받아 포크를 그 높이로 올리고 내립니다. 왼쪽 영상은 0.13미터 받침 사이 이송으로, 시뮬레이터가 준 정답 위치로 돈 실행입니다. 개발 중 실패는 세 가지였습니다. 첫째는 앞 장에서 말씀드린 SLAM 위치 튐으로, 반사점이 150개보다 적은 스캔을 거르자 다섯 번 모두 마쳤습니다. 다만 스캔을 1분 정도 거른 뒤 처음 받는 스캔에서 위치가 10센티미터쯤 튀는 문제가 남아 있어, 다시 받을 때 더 엄격한 기준을 두는 안을 검토하고 있습니다. 둘째는 포크 처짐을 작게 계산해 목표 높이 허용 2밀리미터를 맞추지 못하고 멈춘 경우로, 시뮬레이터에서 측정한 평형으로 처짐 모형을 다시 맞췄습니다. 셋째는 선반 칸에 놓은 뒤 출구 쪽이 장애물로 판정돼 막힌 경우로, 출구 구간의 판정을 면제해 해결했습니다. 받침 높이를 0.13미터로 한 것은 포크 승강 범위에서 처짐과 들림 여유를 빼면 상한이 약 0.135미터이기 때문이고, 실제 컨베이어 높이는 마지막에 여쭙겠습니다. 실차는 받침에서 집어 바닥에 놓는 흐름만 프로그램에 넣었고, 포크 높이 센서를 연결한 뒤 시험합니다. (전환)""",
    [(f'{ROBOT} docs/validation/2026-12-05-conveyor-sparse-scan-gate.md', 'conveyor_raised(집기 · 놓기 모두 0.13 m 받침) MODE=slam s0–s2 성공, 하역 오차 17.3 / 27.6 / 13.1 mm'),
     (f'{ROBOT} docs/validation/2026-12-04-lift-height-a2b2-isaac.md', 'aisle_rack_level(바닥에서 집어 0.13 m 선반 칸) MODE=slam s0–s2 성공, 하역 오차 6.8 / 8.5 / 6.4 mm; 0.13 m 는 Isaac 처짐에 맞춘 시험 장면 값'),
     (f'{ROBOT} docs/plans/2026-12-08-real-raised-surface-17a.md', '실차 경로의 받침 집기 → 바닥 놓기, HIL 시험'),
     ('ws1 /home/projects/forklift/test_runs/la2a_smoke_83387ee6/conveyor_raised/run/view_chase.mp4', 'MODE=truth(정답 위치) seed 0 성공, sha256 7384de7a267dd584…; 8–112 s(접근 · 집기 · 운반 · 놓기)를 끊지 않고 4 배속 26 s'),
     (f'{ROBOT} docs/plans/2026-12-03-lift-height-surfaces.md', '처짐 유효값 3.70 kg · 3838 N/m(빈 포크 9.45 mm, EPAL 6 22.05 mm), 높이 상한 0.27 − 처짐 − 들림 여유 0.065 = 0.1355 m'),
     (f'{V}/2026-12-05-truth-exit-exempt-aisle-rack.md', '선반 칸 놓기 뒤 출구 occupied → 출구 접두 면제, 짝 비교 실패 2 → 완주 2(장면마다 seed 1)'),
     (f'{V}/2026-12-05-conveyor-sparse-scan-gate.md', '남은 것: 약 64 s 보류 뒤 첫 통과 스캔 0.104 m · 1.40° 점프, 제안(재진입 약 195, 실차 보류 중 이동 · 회전 한도) 미적용')],
    '영상: Isaac Sim 렌더 (정답 위치 실행), 표: Isaac Sim LiDAR SLAM 실행', '소프트웨어')

# ----------------------------------------------------------------- delivery accuracy
add(T('S08_NAME'), T('S08_NAME'), 50, f"""
<h2 class="headline">{T('S08_HEAD')}</h2>
<div class="dl14w grow">
<div class="stack dl14c"><p class="panel-h">{T('S08_CH_TITLE')}</p>{delivery_chart()}</div>
<div class="stack dl14r">{table(cells('S08_TH'), rows('S08', 4), 'comparison h7 dlt14')}</div>
</div>
{band('S08_BAND')}
""",
    """하역 정확도입니다. 인식과 SLAM을 켠 연속 이송 시험에서 하역을 마친 82건의 하역 오차, 즉 팔레트를 내려놓은 위치와 목표 위치의 수평 거리를 모았습니다. 중앙값이 14.7밀리미터, 상위 10퍼센트 경계가 33.1밀리미터, 가장 큰 값이 43.9밀리미터입니다. 시뮬레이션의 하역 성공 판정선 8센티미터 안에 82건 모두 들어왔습니다. 하역 전에는 하역 구역에 둔 LiDAR 높이의 표지를 보고 스캔 정합으로 위치를 한 번 더 보정합니다. 실제 현장에 이런 표지를 둘 수 있는지는 마지막에 여쭙겠습니다. (전환)""",
    [(CTS, 'missions.csv: done 82 건 delivery_error — 중앙 14.7 · p90 33.1 · 최대 43.9 mm; 팔별 D 48(최대 42.7) · Dp 12(43.9) · O0 12(42.1) · O6 10(30.6) — 분포는 팔을 합쳐 그렸고 비율은 쓰지 않음'),
     (f'{ROBOT} src/forklift_core/mission/delivery.py', '하역 판정 delivery_error < 0.08 m'),
     (f'{ROBOT} PR #99', '하역 칸 뒤 LiDAR 높이 표지 장면(_m)과 하역 전 스캔 정합')],
    '그래프: 하역 오차 분포 (5 mm 구간, Isaac 연속 이송 82건)', '소프트웨어')

# ----------------------------------------------------------------- localization
add(T('S09_NAME'), T('S09_NAME'), 85, f"""
<h2 class="headline">{T('S09_HEAD')}</h2>
<div class="rel12 grow">
<div class="map12">
{img('s06_map.png', 'SLAM으로 만든 홀 지도. 검은 벽과 회색 짐 더미 사이에 출발점이 색 점으로 찍혀 있음. 초록 점이 대부분이고, 파란 점 두 개, 빨간 점 14개는 지도 아래쪽 절반에 있음', None, 'shot mapf12')}
<div class="maplg12">{lgd(('dot', MAP_GREEN, LEG['map_green']), ('dot', MAP_BLUE, LEG['map_blue']), ('dot', MAP_RED, LEG['map_red']))}</div>
</div>
<div class="stack">{table(cells('S09_TH'), rows('S09', 4), 'comparison h7 lc14')}</div>
</div>
{band('S09_BAND')}
""",
    """LiDAR 위치 추정에서 실패한 경우입니다. 위치를 알려 주지 않고 차를 켜서 지도 위 자기 위치를 스스로 찾게 했을 때, 여든네 곳 중 열여섯 곳은 찾지 못하고 사람에게 넘겼습니다. 틀린 위치로 확정한 경우는 없었습니다. 왼쪽 지도의 빨간 점처럼 열여섯 곳은 모두 같은 모양의 선반 칸이 6미터 간격으로 반복되는 홀 남쪽이었고, 후보가 여럿이라 고르지 못한 경우가 열한 곳이었습니다. 앞뒤로 0.3미터 움직여 다시 찾게 해 봤지만 두 곳만 구제돼 기본으로 넣지 않았습니다. 대신 운용자가 지도에서 대략 위치를 찍으면 그 근처만 다시 맞추게 해서 서른네 곳 중 서른 곳을 구제했습니다. 이때 운용자가 6미터 옆 칸을 잘못 찍어도 출발 검사를 통과하는 위험이 있어, 운용자가 지정한 출발에서는 자율 임무를 막도록 차량 쪽에 차단을 넣었습니다. 일자 배치 출발점처럼 스캔 점이 너무 적은 곳은 아직 위치 찾기를 시도하지 않고, 조금 움직여 다시 시도하는 방안을 검토하고 있습니다. 주행 중 오차는 가장 클 때 7센티미터였고, 그 원인은 아직 분리하지 못했습니다. (전환)""",
    [(SLAC, '요약 4.1: N · O 각 8 세션, 적용 위치 p90 3.3–5.3 cm · 최대 4.2–7.1 cm, 오도메트리만 최대 0.55–0.82 m; 4.2 상자 추가(O) 영향 안 보임 8/8'),
     (ROM, '같은 지도 · 출발 목록 83: 제자리 67(80.7 %), 이동 뒤 2, 틀린 확정 0'),
     (W12, '06 장 지도 s06_map.png(make_map.py) 재사용 — 출처는 week-12 SOURCES.md'),
     (f'{V}/2026-10-29-b-p2d-start-relocalization.md', '유효 84 중 68 확정 · 16 운용자 · 틀림 0, 실패 16 모두 남쪽 반복 선반 칸'),
     (f'{ROBOT} docs/plans/2026-10-31-operator-placed-start.md', '실패 재분류: 반복 칸 11, 참값이 후보 4개 밖 2, 30 s 마감 2, 통로 방향 미끄러짐 1'),
     (f'{V}/2026-10-31-f1-operator-placed-start.md', '운용자 지정 + 국소 재정합 30/34 구제 · 틀림 0, 이웃 칸 오지정 4/4 출발 검사 통과 → 차량 측 자율 차단')],
    '그림: SLAM 지도 위 출발점별 결과, 표: 위치 추정 시험 (Isaac 시뮬레이션)', '소프트웨어')

# ----------------------------------------------------------------- multiple pallets
add(T('S10_NAME'), T('S10_NAME'), 80, f"""
<h2 class="headline">{T('S10_HEAD')}</h2>
<div class="rc14 grow">
{video('dk10_cam.mp4', '지게차 카메라 시점. 대상 팔레트를 다시 관측하고 다가가 포크를 넣음', T('S10_CAP1'), 'shot rc14a')}
{video('dk10_top.mp4', '같은 실행을 위에서 본 장면. 재관측 지점에서 정렬선으로 옮긴 뒤 곧게 들어가 포크를 넣음', T('S10_CAP2'), 'shot rc14b')}
<div class="stack rc14r">{table(cells('S10_TH'), rows('S10', 4), 'comparison h7 rct14')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}</div>
</div>
{band('S10_BAND')}
""",
    """팔레트 인식에서 실패한 경우입니다. 중간 미팅 무렵에는 삽입 직전 근거리 재관측이 0.94미터 옆 칸의 팔레트를 골랐습니다. 원거리 인식은 맞았는데, 근거리 검출기가 예상 위치를 보지 않고 점수가 가장 높은 후보를 골랐기 때문입니다. 지금은 원거리에서 정한 위치 0.2미터, 15도 안의 후보만 고릅니다. 학습 모델은 재현율이 98.6퍼센트이고, 규격 맞춤 단계가 판정 문턱 근처에서 결과가 뒤집혀 놓치는 경우가 있었습니다. 마스크를 깊이로 다듬어 봤지만 줄지 않아 넣지 않았습니다. 가장 큰 남은 문제는 실제 카메라입니다. 팀이 찍은 D435i 영상에서는 1미터 안에서 팔레트를 하나도 찾지 못했습니다. 앞면 깊이가 기준보다 넓게 흩어졌기 때문이고, 차체에 딸린 장난감 팔레트의 다리가 윗판보다 1에서 2센티미터 들어가 있어 앞면이 두 층인 것이 유력한 원인입니다. 두 층 앞면을 맞추는 이 팔레트 전용 형식을 만들어 0.5미터 삽입 판정은 모두 통과했지만, 실차 인식에는 아직 쓰지 않습니다. (전환)""",
    [(f'{ROBOT} PR #57 (6853ca1)', '학습 제안기: YOLO11s-seg, Isaac 합성 8,160 장면(색 · 조명 무작위), dev 팀 잡음 재현율 98.6 %'),
     (f'{ROBOT} PR #51 (531f92f)', '추적 · 융합 evaluation_i: 정체 오류 0, 유지 98.8 %, 융합 20 mm · 2° 거리 1.3–1.5 m (oracle 기하 · CPU 리그)'),
     (f'{ROBOT} docs/design/2026-10-15-pallet-recognition-generality.md', '대상 선택 = 작업 지시 구역 + 자율 보완(가장 가까운 접근 가능), 애매하면 콘솔 선택'),
     (RENDER, 'dk_epal_random_1_s0: riib random_1, learned 원거리 인식 · SLAM · BOTTOM_DECK=auto, --robot-camera · VIEWS=quarter,chase; 영상은 원본 106.7–139.0 s(옆면 검사 뒤 2차 관측 → 삽입 완료 136.3 s 뒤), 옆면 검사 25.0–106.7 s 는 생략'),
     (f'{ROBOT} docs/validation/2026-10-22-near-recapture-scenes.md', '근접 캡처가 0.936 m 옆 칸 선택(진짜 팔레트 6위, 원거리 2.4 cm) → 예상 위치 0.20 m · 15° 안에서만 선택'),
     (f'{V}/2026-10-19-recognition-stage3-learned-proposals.md', '재현율 98.6 %(1,004), 새 놓침 19/377(5.04 %), 마스크 깊이 다듬기 IoU 0.894 → 0.918 에도 놓침 19–21 로 불채택'),
     (f'{V}/2026-11-18-real-d435i-offline-recognition.md · 2026-12-07-real-d435i-bundled-offline.md', '실 D435i 1 m 안 0/120(앞면 흩어짐 13–20 mm > 10 mm, 다리 10–18 mm 안쪽), 전용 형식 0.5 m C 16/16 · 1.5 m 17–21/21 · 2.0 m 0/21, 실차 인식 금지 유지')],
    '영상: Isaac Sim 지게차 카메라와 상부 시점 (이번 렌더)', '소프트웨어')

# ----------------------------------------------------------------- bottomless pallet / shelf
add(T('S11_NAME'), T('S11_NAME'), 65, f"""
<h2 class="headline">{T('S11_HEAD')}</h2>
<div class="bt14 grow">
{video('dk11_grounded.mp4', '밑판 없는 팔레트 장면. 지게차가 팔레트를 다시 관측한 뒤 포크를 넣고 들어 하역 구역으로 옮기고 돌아옴', T('S11_CAP1'), 'shot bt14a')}
<div class="stack bt14r">{table(cells('S11_TH'), rows('S11', 4), 'comparison h7 bd14')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}</div>
</div>
{band('S11_BAND')}
""",
    """밑판 없는 팔레트입니다. 처음에는 밑판이 없는 것을 팔레트가 아닌 것으로 거르려 했는데, 팔레트가 아닌 장면 예순다섯 개 중 열세 개에서 잘못 검출했고 열세 개 모두 밑판 없는 팔레트였습니다. 진입면에서는 밑판 띠 하나 차이라 색으로도 깊이로도 가르기 어려웠습니다. 그래서 밑판 없는 팔레트도 집는 대상으로 정하고, 근거리 재관측에서 밑판 높이를 판정에서 뺐습니다. 그 대신 선반의 진입면이 밑판 없는 팔레트처럼 보이는 위험이 생겼습니다. 옆면에 블록 줄이 보여야 하고 깊이 방향으로 막힌 면은 거부하는 옆면 검사를 넣어 막힌 선반은 모두 걸렀지만, 다리만 있는 선반은 아직 통과합니다. 또 옆면을 보러 도는 데 팔레트마다 80초쯤 더 들어 완주 시간이 절반쯤 늘기 때문에, 과제 요구에 없고 막힌 선반이 현장에서 드물다는 판단으로 기본은 끄고 선택 기능으로 남겼습니다. (전환)""",
    [(BDS, 'structure 결론 표: S+ line_2_m_side · random_1_m_side 각 3/3 두 면 present → 완주, S+g grounded 3/3 두 면 absent → 허가 → 완주; 완주 사이클 +73.2–86.5 s(약 +50 %)'),
     (f'{ROBOT} docs/validation/2026-10-20-bottom-deck-side-evidence.md', 'Isaac 검사 끔 대조(979dcd3, learned 원거리 인식, seed 0–2): grounded 3/3 집어 사이클 완료(이전 버전)'),
     (f'{ROBOT} docs/decisions/0004 D6 (2026-10-27 개정)', '밑판 없는 팔레트는 집는 대상'),
     ('사용자 결정 (총괄 전달, 2026-12-03)', '밑판 structure 검사는 기본에서 끄고 옵션으로만 남김(과제 · 회사 요구가 아니고, 거르려던 닫힌 받침대는 현장에서 흔하지 않음); 코드 기본값 전환은 아직'),
     ('근거리 관문', 'riib NEAR=on: --near-capture-lower waive — 하부(밑판 높이) 띠를 관문으로 보지 않음'),
     (RENDER, 'dk_grounded_random_1_s0(grounded, BOTTOM_DECK=auto → structure, quarter 영상): 영상은 원본 107.0–253.2 s(옆면 검사 뒤 2차 관측 → 임무 완료), 옆면 검사 25.0–107.0 s 는 생략'),
     (f'{V}/2026-10-19-recognition-stage3-learned-proposals.md', '음성 13/65(20 %, 목표 10 %) 모두 grounded — 진입면 구분 불가'),
     (f'{V}/2026-10-27-bottomless-pr3-cpu.md', '앞 레일 선반 정면 판별 0/24, 옆면 검사 막힌 선반 4종 각 72/72 closed_face 거부, shelf_legs 72/72 허가(받아들인 위험)')],
    '영상: Isaac Sim (이번 렌더)', '소프트웨어')

# ----------------------------------------------------------------- non-standard
add(T('NS_NAME'), T('NS_NAME'), 110, f"""
<h2 class="headline">{T('NS_HEAD')}</h2>
<div class="vt14 ns16 grow">
{img('ns_toypallet.jpg', '차체와 같이 온 검은 플라스틱 장난감 팔레트 실물. 격자형 상판과 모서리 다리', T('NS_CAP'), 'shot')}
<div class="stack">{table(cells('NS_TH'), rows('NS', 7), 'comparison h7 flt16')}</div>
</div>
{band('NS_BAND')}
""",
    """비규격 팔레트와 비정형 상황을 종류별로 모았습니다. 여기 인식 수치는 Isaac의 단순화한 팔레트 장면으로 만든 개발용 평가 세트 결과입니다. 규격 팔레트 두 종은 둘 다 인식하지만, 포크 간격 하나로 두 형상을 다 집지는 못합니다. EPAL 간격에서는 T11 포크 여유가 36밀리미터로 필요한 66밀리미터에 모자랍니다. 여러 팔레트가 나란히 있을 때는 여러 프레임 추적으로 중복 없이 골라내지만, 앞뒤로 놓인 T11은 42개 장면 중 37개를 놓쳤고 원인은 아직 모릅니다. 쌓인 팔레트는 층을 나눠 인식하는 데까지만 했습니다. 일부 파손 팔레트와 치수가 다른 팔레트도 인식만 평가했고, 파손 팔레트는 42개 장면 중 13에서 14개를 놓치고 위험한 자세 추정이 10에서 13개 나왔습니다. 집기는 아직 하지 않았습니다. 왼쪽 사진은 차체와 같이 온 플라스틱 팔레트입니다. 다리가 상판보다 안쪽에 있어 앞면이 두 층으로 찍히고, 그래서 실제 D435i 영상에서는 1미터 안에서 인식하지 못했습니다. 전용 형식을 만들어 1.5미터에서는 인식하지만, 포크 여유가 모자라 집기는 보류했습니다. 장애물은 갑자기 나타난 상자에 멈추고 다시 계획하는 데까지 됩니다. 장애물 판정이 깜빡여 경로를 잃은 경우가 두 번 있었고, 움직이는 사람이나 낮은 물체는 아직 다루지 못합니다. 현장에서 실제로 어떤 팔레트가 가장 문제가 되는지는 마지막에 여쭙겠습니다. (전환)""",
    [(f'{V}/2026-10-17-recognition-measured-noise.md', '참값 마스크 · 팀 실측 D435i 잡음 · 각 42 장면(개발 세트, eval 미열람): 나란히 EPAL 21 · T11 18 놓침, 앞뒤 T11 37 · EPAL 16, 적층 11 · 22, 파손 EPAL 13 · T11 14 놓침 / 위험 10 · 13, 비규격 135 중 79'),
     (f'{V}/2026-10-22-t11-bottom-deck.md · 2026-10-22-t11-shallow-cycle.md', 'T11 0.29 m 간격 깊은 시험품 0/6, 0.3725 m 간격 7/7 fork_spacing_adjust(여유 36.25 mm < 66 mm), 얕은 시험품 7/7'),
     (f'{V}/2026-10-18-recognition-stage2b3h-layout-split.md · 2026-10-23-scene-replan.md', '여러 프레임 추적 중복 0(CPU, 참값 마스크), 이웃 팔레트 Isaac 임무 15/17'),
     (f'{ROBOT} docs/design/2026-10-15-pallet-recognition-generality.md', '파손 팔레트는 거부하지 않고 집는 것이 목표, 적층 집기는 다음 설계(작성 안 됨)'),
     (f'{V}/2026-11-18-real-d435i-offline-recognition.md · 2026-12-07-real-d435i-bundled-offline.md', '실 D435i 1 m 안 0, 앞면 흩어짐 13–20 mm > 10 mm(다리 10–18 mm 안쪽), 전용 형식 1.5 m 통과; 포크 여유 45 < 66 mm 로 집기 보류'),
     (f'{ROBOT} docs/plans/2026-10-04-lidar-obstacle-map.md · 2026-10-14-obstacle-stop-episode.md', '1.3 m 상자 출현 5/5 완주, 점유 깜빡임 2건 obstacle_blocked / no_path(접촉 0)'),
     ('사진', 'ns_toypallet.jpg: week-05 30_chassis_pallet.jpg(2026-09-30 실물 사진, EXIF 제거)의 팔레트 부분을 자름')],
    '표: 팔레트 종류와 비정형 상황별 대응 · 사진: 동봉 팔레트 실물', '소프트웨어')

# ----------------------------------------------------------------- console
add(T('S12_NAME'), T('S12_NAME'), 50, f"""
<h2 class="headline">{T('S12_HEAD')}</h2>
<div class="cs14 grow">
{img('c07_queue.png', '운용 콘솔 작업 대기열 카드. 남은 팔레트 전부 옮기기 버튼과 재개 · 멈춤 · 비우기 버튼, 진행 중 임무', T('S12_CAP1'), 'shot cs14a')}
{img('c07_health.png', '운용 콘솔 상태 · 경보 목록. 제어 연결, 미디어 연결, 위치, 스캔, 지도, 정지, 구동 허가 등이 초록 점과 함께 나열됨', T('S12_CAP2'), 'shot cs14b')}
{img('c07_summary.png', '운용 콘솔 미션 결과 카드. 완료 · 실패 · 취소 수와 팔레트별 완료 / 전체 표', T('S12_CAP3'), 'shot cs14c')}
</div>
{band('S12_BAND')}
""",
    """운용 콘솔입니다. 상용 지게차 관제 시스템 일곱 가지의 기능을 비교해, 개발 차량에 먼저 필요한 세 가지를 넣었습니다. 왼쪽은 작업 대기열로, 남은 팔레트 전부 옮기기 한 번으로 이송 임무를 대기열에 넣고 멈추거나 재개할 수 있습니다. 가운데는 장비 상태와 경보로, 제어 연결과 위치, 스캔, 지도, 정지 상태, 구동 허가를 한 화면에서 보고 이상이 생기면 경보를 띄웁니다. 오른쪽은 실적 요약으로 임무 결과와 팔레트별 완료 수를 보여 줍니다. 같은 콘솔이 Isaac의 시뮬레이션 차량과 실제 차량을 같은 방식으로 다룹니다. (전환)""",
    [(W09, '07 장 캡처 c07_queue · c07_health · c07_summary (가짜 차량 console.mock_vehicle, 2026-10-28) — 출처는 week-09 SOURCES.md'),
     (f'{ROBOT} PR #87 · #90 · #93 · #95', 'FMS 사례 조사(제품 7종) → 대기열 · 상태 · 경보 · 실적 요약')],
    '그림: 운용 콘솔 화면 (9주차 캡처 재사용)', '소프트웨어')

# ----------------------------------------------------------------- system
add(T('S13_NAME'), T('S13_NAME'), 60, f"""
<h2 class="headline">{T('S13_HEAD')}</h2>
<div class="sy14 grow">
<div class="sy14p">
{img('hw_jetson.jpg', 'NVIDIA Jetson Orin Nano 개발 키트 보드', None, 'shot')}
{img('h02_board_top.jpg', '메인보드 V1.0 3D 렌더 윗면', None, 'shot')}
{img('hw_d435.jpg', 'Intel RealSense 깊이 카메라', None, 'shot')}
{img('hw_lidar.jpg', 'SLAMTEC RPLIDAR A2 2D 라이다', None, 'shot')}
</div>
<div class="stack sy14r">{table(cells('S13_TH'), rows('S13', 4), 'comparison h7 syt14')}</div>
</div>
{band('S13_BAND')}
""",
    """여기서부터 하드웨어입니다. 중간 미팅 때 말씀드린 구성 가운데 새로 정해진 것은 전원과 하위 제어입니다. 자체 설계한 메인보드 V1.0 하나가 12볼트 배터리에서 모터용 12볼트, 보드와 센서용 5볼트, Jetson용 19볼트를 모두 만듭니다. 하위 제어는 이 메인보드의 STM32H743이 맡고, Jetson과는 USB로 연결해 명령이 끊기면 차를 세웁니다. 센서는 D435i와 RPLIDAR A2M12이고, D435i에 들어 있는 IMU 자이로를 차의 방향 보정에 씁니다. (전환)""",
    [(W11, '09 장 전력 · 제어 계통(12 V · 5 V · 19 V, Jetson ↔ STM32H743 USB, DRV8244 × 4, 엔코더 MT6701 × 2 · KTH7801 × 2)'),
     ('사진', 'hw_jetson.jpg NVIDIA 제품 페이지 이미지(© NVIDIA), h02_board_top.jpg EasyEDA 3D 렌더(9주차), hw_d435.jpg Wikimedia Commons Marc Auledas CC BY-SA 4.0, hw_lidar.jpg 과제 브리프 3쪽 — SOURCES.md')],
    '그림: 제품 사진과 메인보드 설계 렌더', '하드웨어')

# ----------------------------------------------------------------- main board
add(T('S14_NAME'), T('S14_NAME'), 55, f"""
<h2 class="headline">{T('S14_HEAD')}</h2>
<div class="mb14 grow">
{img('h02_board_top.jpg', '메인보드 V1.0 3D 렌더 윗면. 위쪽에 코어 보드 헤더, 아래쪽에 모터 단자', T('S14_CAP1'), 'shot mb14a')}
{img('h03_board_side.jpg', '책상 위의 실제 메인보드를 옆에서 본 사진. 파란 방열판을 붙인 드라이버 칩 넷과 노란 커넥터 넷, 위에 겹친 Jetson, 왼쪽에 검은 80 mm 팬', T('S14_CAP2'), 'shot mb14b')}
<div class="stack mb14r">{table(cells('S14_TH'), rows('S14', 4), 'comparison h7 mbt14')}</div>
</div>
{band('S14_BAND')}
""",
    """메인보드입니다. 기존 장난감 지게차의 제어기는 릴레이로 모터를 켜고 끄기만 해서 속도나 위치를 정밀하게 제어할 수 없었고, 그래서 하위 제어 보드를 직접 설계했습니다. 메인보드 V1.0은 114.2 곱하기 91.6밀리미터로, STM32H743 코어 보드를 얹고 모터 드라이버 네 개와 세 가지 전압의 전원부를 담았습니다. 엔코더 보드와, 절대 엔코더 신호를 차동 신호로 바꿔 메인보드까지 보내는 변환 보드도 함께 설계했습니다. 오른쪽 사진이 11월 24일에 납땜과 조립을 마친 실물로, 위에 Jetson을 겹쳐 얹은 모습입니다. 이때 펌웨어를 처음 올렸고, 30초 연속 통신에서 빠진 메시지가 없고 명령 왕복 시간은 가장 길어도 9.14밀리초였습니다. 비상정지는 보드 밖에서 콘솔과 통신 끊김 정지로 처리하고, 이 V1.0을 실차까지 그대로 씁니다. (전환)""",
    [(ARRIVE, '2 절 S0: fw-normal 굽기 · 검증 통과, 링크 30 s seq_gaps 0 · frame_errors 0 · rtt 최대 9.14 ms(mcu 주기 10 ms)'),
     (W11, '10 장 보드 4종(메인보드 114.2 × 91.6, MT6701 · KTH7801 엔코더 보드, STDS 변환 보드)'),
     (LEAD, 'PCB V1.0 이 최종판, 비상정지는 PCB 밖 소프트웨어(사용자 2026-11-18)'),
     ('그림', 'h02_board_top.jpg (9주차 EasyEDA 렌더), h03_board_side.jpg (팀 사진 photos/20261201_215956.jpg 자름, 15주차와 같은 파일) — SOURCES.md')],
    '그림: 메인보드 V1.0 설계 렌더와 실물 사진 (팀 촬영)', '하드웨어')

# ----------------------------------------------------------------- devices
add(T('S15_NAME'), T('S15_NAME'), 45, f"""
<h2 class="headline">{T('S15_HEAD')}</h2>
<div class="dv14 grow">
<div class="dv14p">
{img('hw_jetson.jpg', 'NVIDIA Jetson Orin Nano 개발 키트 보드', None, 'shot')}
{img('hw_d435.jpg', 'Intel RealSense 깊이 카메라', None, 'shot')}
</div>
<div class="stack dv14r">{table(cells('S15_TH'), rows('S15', 4), 'comparison h7 dvt14')}</div>
</div>
{band('S15_BAND')}
""",
    """실제 장비 연결입니다. 11월 17일에 하위 제어 보드와 노트북, Jetson을 각각 10분씩 연결했을 때 통신 누락이 없었고 명령 왕복 시간은 가장 길어도 약 10밀리초였습니다. Jetson은 최대 성능 모드에서 여섯 코어에 5분 동안 최대 부하를 걸어도, 20밀리초마다 보내야 하는 명령 간격이 가장 길 때 29.6밀리초로 기준 80밀리초 안이었습니다. D435i는 Jetson에 연결해 관성 센서를 2분 동안 기록했고 자이로 400헤르츠, 가속도 200헤르츠로 빠짐없이 들어왔습니다. 이 관성 센서는 SLAM의 방향 보정에 쓰려는 것입니다. LiDAR는 차체에 달아 Jetson에 연결했고, 원격조종하는 동안 스캔이 운용 콘솔의 장애물 지도에 나오는 것을 12월 9일에 확인했습니다. (전환)""",
    [(HWDAY, 'H743 링크: 노트북 · Jetson 각 600 s, seq 틈 0, 왕복 최대 10.15 · 10.26 ms; 다리 정체 MAXN_SUPER 부하 최대 29.6 ms(기준 80 ms 미만); D435i IMU 120.2 s 자이로 399.8 Hz · 가속도 200.1 Hz · dropped 0; A2M12 는 12-09 Jetson 연결 · 원격조종 중 콘솔 장애물 지도 표시(총괄 기록)'),
     ('사진', 'hw_jetson.jpg © NVIDIA, hw_d435.jpg Commons CC BY-SA 4.0 — SOURCES.md')],
    '그림: 제품 사진, 표: 2026-11-17 실제 장비 확인', '하드웨어')

# ----------------------------------------------------------------- motor bench
add(T('S16_NAME'), T('S16_NAME'), 60, f"""
<h2 class="headline">{T('S16_HEAD')}</h2>
<div class="bn14 grow">
{img('h16_bench.png', '운용 콘솔의 모터 벤치 화면. 축 · 측정 · 모드 선택, 듀티와 시간 입력, 시작 · STOP · DISARM 버튼, 오른쪽에 최근 10초 바퀴 카운트와 전류 그래프', T('S16_CAP1'), 'shot bn14a')}
<div class="stack bn14r">{table(cells('S16_TH'), rows('S16', 4), 'comparison h7 bnt14')}</div>
</div>
{band('S16_BAND')}
""",
    """모터 구동 시험입니다. 차체에 달기 전에 모터를 따로 메인보드에 연결하고, 운용 콘솔 안의 벤치 화면에서 축과 모드, 듀티와 시간을 골라 돌려 봤습니다. 11월 30일에는 조향 모터와 절대 엔코더로 반 바퀴 거리 정지를 시험했는데, 목표 2,048카운트에서 2,055카운트에 출력을 끊었습니다. 10초 동안 제자리 유지도 끝 오차 없이 버텼습니다. 12월 2일에는 바퀴 모터를 듀티 1.0, 무부하, 12볼트로 돌려 모터축 최고 초당 199.9회전, 바퀴로 초당 15.6라디안을 확인했습니다. 또 위치를 유지하는 동안 손으로 축을 꽉 잡아도 4암페어 전류 제한으로 12.9초를 버텼고, 드라이버 고장이나 과열은 없었고 놓으면 제자리로 돌아왔습니다. 바닥 주행에 쓸 바퀴 속도 제어는 구현해서 지금 시험하고 있습니다. (전환)""",
    [(BENCH, 'bench9 실보드: ④ 거리 0.5 회전 목표 2,048 → 차단 2,055(+7), ⑥ here 10 s 끝 오차 0(조향 KTH 를 M 모터 축에 시험 장착)'),
     (LEAD, '2026-12-02 bench15 실보드: duty_L_20261202_231002 듀티 1.0 무부하 최고 199.9 rev/s(정상 198–199, 바퀴 15.6 rad/s, 12 V 는 구두 확인), hold_L_20261202_230907 4 A 제한 구속 12.9 s · FAULT 0 · TSD 0 — 기록은 Jetson ~/bench_runs/(콘솔-실차자율 세션 확인, 저장소 사본 없음); 속도 모드 정착 실행 없음'),
     (f'{V}/2026-11-28-bench-console-c-browser.md', '캡처 after_bench_driving.png(가짜 차량 연결 화면) 에서 벤치 패널만 잘라 씀')],
    '그림: 운용 콘솔 모터 벤치 화면 (가짜 차량 연결 캡처)', '하드웨어')

# ----------------------------------------------------------------- printed parts
add(T('S17_NAME'), T('S17_NAME'), 45, f"""
<h2 class="headline">{T('S17_HEAD')}</h2>
<div class="pp14 grow">
{img('h17_stack.png', 'CAD 렌더. 메인보드 위에 주황색 거치대로 Jetson 을 겹쳐 얹고 옆면에 80 mm 팬을 단 조립', T('S17_CAP1'), 'shot pp14a')}
{img('h17_encoder.png', 'CAD 렌더. RS-550 모터 뒤쪽 캔에 노란 고리와 주황 받침으로 엔코더 보드를 고정한 마운트', T('S17_CAP2'), 'shot pp14b')}
{img('h17_cap.png', 'CAD 렌더. 구멍 지름을 옆면에 새긴 주황색 원통 캡 세 개', T('S17_CAP3'), 'shot pp14c')}
{img('e_tower.png', 'CAD 렌더. 조향 축을 둘러싸는 주황 원통 타워, 위에 엔코더 기판을 놓는 자리', T('S17_CAP4'), 'shot pp14d')}
</div>
{band('S17_BAND')}
""",
    """3D 프린트 부품입니다. 왼쪽은 Jetson과 메인보드를 한 거치대에 겹쳐 얹고 80밀리미터 팬을 단 조립입니다. 메인보드에 나사 구멍이 없어 걸쇠로 끼우는 거치대와 받침 트레이를 만들었고, 1차 출력물로 맞춰 본 뒤 고쳤습니다. 가운데는 RS-550 모터 뒤에 엔코더 보드를 고정하는 마운트로, 모터 캔에 끼워 엔코더 칩을 축 중심에 맞춥니다. 절대 엔코더용과 자기 엔코더용 두 가지가 있습니다. 세 번째는 조향축 끝에 자석을 고정하는 캡으로, 축 지름 10밀리미터에 맞는 구멍 지름을 고르려고 세 가지 지름의 시험품을 뽑았습니다. 오른쪽은 새로 설계한 조향 엔코더 타워로, 조향축 자석 바로 위에 엔코더 보드를 세웁니다. 이 부품들은 모두 출력해 실제 차량에 달았고, 12월 8일 첫 주행에 썼습니다. 화면의 그림은 설계 렌더입니다. (전환)""",
    [(f'{ROBOT} artifacts/cad/driver-fan-mount/jetson_stack/ (git 무시, 로컬)', 'README: 개정 3 = 1차 출력 피드백, 받침 트레이 추가; render_assembly_iso_fan_side.png 의 제목 줄을 잘라냄'),
     (f'{ROBOT} artifacts/cad/rs550-encoder-mount/', 'README 개정 6(2026-12-02, KTH 세트 출력 뒤); render_kth_assembly.png 왼쪽 그림만, 제목 줄 잘라냄'),
     (f'{ROBOT} artifacts/cad/steer-shaft-magnet-cap/', '맞춤 시험품 구멍 10.20 / 10.35 / 10.50 mm; render_cap_fit_plate.png 오른쪽 그림만, 영문 설명 잘라냄'),
     (f'{ROBOT} artifacts/cad/steer-encoder-tower/', 'render_tower_views.png 첫 그림만, 영문 제목 줄 뺌(15주차 e_tower.png 와 같은 파일); 출력 · 장착 · 12-08 첫 주행 사용은 사용자 확인')],
    '그림: CAD 렌더 (영문 주석을 잘라냄), 부품은 모두 출력해 실차에 장착', '하드웨어')

# ----------------------------------------------------------------- first teleoperated drive (added 2026-12-09)
add(T('SD_NAME'), T('SD_NAME'), 60, f"""
<h2 class="headline">{T('SD_HEAD')}</h2>
<div class="vt14 sd16 grow">
{video('s03_drive.mp4', '넓은 실내 홀의 회색 바닥에서 빨간 장난감 지게차가 원격조종으로 앞뒤로 달리고 좌우로 꺾으며 도는 영상', T('SD_CAP'), 'shot vt14v sd16v')}
<div class="stack vt14r">
{table(cells('SD_TH'), rows('SD', 5), 'comparison h7 sdt16')}
<p class="sdn16">{T('SD_NOTE')}</p>
</div>
</div>
""",
    """12월 8일 밤, 실제 차량을 처음으로 바닥에 내려 원격조종했습니다. 왼쪽 영상처럼 노트북 브라우저의 운용 콘솔에서 Wi-Fi로 조종해 전진과 후진, 좌우 회전을 확인했습니다. 이날은 두 뒷바퀴와 조향 모터만 구동했고, 포크 승강 모터와 높이 센서는 아직 연결하지 않았습니다. 오른쪽 표는 첫 주행에서 맞춘 값입니다. 조향 각도 센서의 가운데와 좌우 끝은 차를 들어 측정해, 센서 기준 좌우 30.3도 범위와 그 가운데 영점을 정했습니다. 같은 전진 명령에 두 뒷바퀴가 서로 반대로 돌아 오른쪽 바퀴의 회전 방향 설정을 뒤집었습니다. 조향을 끝까지 꺾고 출발하면 바퀴 모터에 5.6암페어가 흘러 메인보드의 5암페어 과전류 보호가 차를 세웠기 때문에, 보호 한도를 모터 구속 전류 수준인 10암페어로 올렸고 드라이버 칩 자체 보호는 그대로 둡니다. 조종 입력이 0.2초쯤 끊기면 0.3초인 명령 유효 시간이 지나 멈췄기 때문에, Jetson의 Wi-Fi 절전을 끄고 유효 시간을 1초로 늘렸습니다. 운용 콘솔은 부품 하나가 없거나 고장이어도 그 기능만 끄고 주행을 이어 가게 했고, 엔코더 값은 두 바퀴와 조향 모두 정상으로 들어옵니다. (전환)""",
    [('forklift docs/references/team-hardware/2026-12-09/ (로컬 전용, 공개 저장소에 없음) videos/20261209_0146_teleop_drive.mp4', '폰 촬영 74.3 s 중 13–49 s 를 1.5 배속(24 s), 1280 × 720, 소리 없음; 사람 얼굴이 보이는 구간은 뺌(15주차와 같은 파일)'),
     (f'{ROBOT} docs/validation/2026-12-08-steering-zero-range.md', '차를 들어 각 끝 두 번: D = 690 카운트(4,096 = 360°) → 반범위 30.32°, 가운데 = 영점'),
     (LEAD, '12-08 밤 첫 주행: 바퀴 L · R 반대 → 오른쪽 부호 반전; 오른쪽 끝까지 꺾고 출발 시 L 5.6 A 로 보드 과전류(5 A) 정지 → 10 A(모터 구속 수치, 사용자 결정), DRV8244 내부 보호 유지; 입력 약 0.2 s 끊김 → 명령 유효 0.3 s 만료 → Jetson Wi-Fi 절전 끔 · 1.0 s(사용자 결정); 승강 모터 · 센서 미연결'),
     ('엔코더 · 부품별 기능 끄기', '두 바퀴 · 조향 엔코더 모두 정상(사용자 확인, 2026-12-09); 부품이 없거나 무효면 그 기능만 끄고 운전(로봇 저장소 PR #760 · #764)')],
    '영상: 2026-12-09 실차 원격조종, 팀 촬영 (사람 얼굴 구간 제외)', '하드웨어')

add(T('RF_NAME'), T('RF_NAME'), 115, f"""
<h2 class="headline">{T('RF_HEAD')}</h2>
{table(cells('RF_TH'), rows('RF', 7), 'comparison h7 rf16')}
{band('RF_BAND')}
""",
    """이 장은 지금까지 만든 것 가운데 실제 지게차로 옮길 수 있는 것과 개발 차량에만 묶인 것을 나눈 것입니다. 경로 계획은 알고리즘이 차체와 무관하고 차량 치수와 조향 한계를 설정에서 읽어 범용입니다. 다만 지금은 앞바퀴 조향을 가정하고 있어서, 뒷바퀴로 조향하는 실제 지게차에는 운동 모델을 더하고 검증해야 합니다. 경로 추종과 도킹은 구조는 그대로 쓰되, 추종 이득과 조향 속도가 시뮬레이션 값이라 실제 차량의 조향 응답을 재서 다시 맞춰야 합니다. LiDAR 위치 추정은 2D LiDAR 지도 기반이라 그대로 옮길 수 있고, 넓은 현장에 맞는 매개변수와 장착 위치 실측이 필요합니다. 팔레트 인식도 팔레트 형상을 설정으로 받는 구조라 범용이지만, 카메라가 바뀌면 잡음과 내부 파라미터를 다시 재고 실제 팔레트 영상으로 다시 학습해야 합니다. 오도메트리는 바퀴와 조향 엔코더 모형이 이 차 전용이고, 실차에서 바퀴 헛돎과 조향 유격이 오차 원인으로 나와 D435i에 내장된 IMU 자이로로 방향을 보정하는 기능을 만들고 있습니다. 이 보정은 실제 지게차에도 그대로 쓸 수 있습니다. 운용 콘솔은 차량과 통신 규격으로만 연결돼 있어 범용입니다. 메인보드와 펌웨어는 이 차 전용이라 옮길 수 없고, 실제 지게차에서는 지게차 제어기에 속도, 조향, 승강 명령을 넘기는 변환부를 새로 만들면 됩니다. 틸트, 사이드시프트, 하중 감지는 지원하지 않습니다. 이 가운데 회사 차량에 먼저 붙여 보고 싶은 것이 있으면 말씀해 주시면 좋겠습니다. (전환)""",
    [(f'{ROBOT} docs/design/real-vehicle-port-review.md', '실차 이식 때 다시 볼 항목 목록'),
     (f'{ROBOT} src/forklift_core/planning/hybrid_astar.py · config/real/vehicle.yaml · sim/models/dls08_measured/parameters.yaml', '곡률 제한 · 후진 1.3 · 전환 비용은 알고리즘 설정, 축간 0.66 m · 조향 0.2618 rad 는 차체 모델에서 읽음'),
     (f'{ROBOT} src/forklift_core/control/path_tracking.py · plant/kinematics.py', '뒷바퀴 축 기준 추종, 조향은 앞바퀴(FL · FR) — 뒷바퀴 조향은 시뮬 모델 생성기만 지원, 전체 경로 미시험'),
     (f'{ROBOT} config/real/vehicle.yaml steering_control', '조향 속도 1.0 rad/s 등 measured: false'),
     (f'{ROBOT} config/real/lidar.yaml · ros2/src/forklift_bringup/config/slam_toolbox_real_survey.yaml', 'A2M12 0.2–12 m, 장착 1.05 m, REAL 값은 작은 현장 잠정값'),
     (f'{ROBOT} config/real/depth.yaml · config/depth_noise_d435i_team.yaml · docs/decisions/0002', 'D435i 640×480 Z16 15 fps 외 거부, 팀 잡음 모형, 형상 prior 에서 판정 기준 유도, 양방향 스트링거 · 개구 3개 이상 미지원'),
     (f'{ROBOT} config/real/imu.yaml · docs/plans/2026-12-09-real-odometry-imu-lidar.md', 'D435i 자이로 200 Hz, 방향 적분 + 정지 · 직진 편향 보정(v5.1), 오차 원인 조향 유격 약 0.117 rad · 바퀴 헛돎'),
     (f'{ROBOT} docs/interfaces/2026-10-13-operator-console-contract-draft.md · docs/design/2026-10-22-fms-case-survey.md', '콘솔 웹소켓 규격, 다대 · WMS/VDA 5050 · 구역 · 배터리 · 권한 미지원'),
     (f'{ROBOT} docs/interfaces/2026-10-22-mcu-link-contract.md', 'DRIVE(뒷바퀴 좌우 rad/s · 조향 q · lift_m) / STATE(엔코더 · 조향 · 승강 · 고장 비트) — 개발 차량 형태의 바퀴 단위 규격'),
     (f'{ROBOT} docs/design/2026-09-10-product-forklift-model.md', '틸트 · 사이드시프트 · 서스펜션 모델 안 함, 하중 감지 없음')],
    '표: 구성 요소별 하드웨어 종속성과 실제 지게차 적용 방법', '실제 적용')

# ----------------------------------------------------------------- schedule
add(T('S18_NAME'), T('S18_NAME'), 45, f"""
<h2 class="headline">{T('S18_HEAD')}</h2>
{table(cells('S18_TH'), rows('S18', 3), 'comparison h7 sch14')}
{band('S18_BAND')}
""",
    """남은 일정입니다. 10월 중순부터 11월까지 시뮬레이션에서는 시연 시나리오와 연속 이송, 인식과 위치 추정, 콘솔 기능을 진행했고, 하드웨어는 메인보드 설계부터 제작, 펌웨어, Jetson과 카메라 연결까지 마쳤습니다. 12월 초에는 시뮬레이션에서 받침 높이 집고 놓기를 완주해 실차 프로그램에 넣었고, 하드웨어는 차체에 달아 첫 원격조종 주행과 조향 영점 측정을 마쳤습니다. 다음 단계는 엔코더와 LiDAR로 실제 공간의 지도를 만들고, 조향 유격 보정과 포크 높이 센서 연결, 직진 틀어짐 측정을 거쳐 실제 차량으로 운반 임무를 하는 것입니다. (전환)""",
    [(LEAD, '남은 순서: 실차 지도 작성 → 실차 위치 추정 → 실차 운반 임무; 시점(12월 중)은 화면 · 원고에서 뺌(사용자 2026-12-09)'),
     ('12-08 · 12-09', '차체 장착 · 첫 원격조종 주행 · 조향 영점 · 범위 측정, 받침 높이 집기 · 놓기 Isaac 완주(12-04 · 12-05)'),
     (ARRIVE, '메인보드 제작 2026-11-24'), (BENCH, '벤치 2026-11-30')],
    '표: 시기별 진행과 계획', '결론')

# ----------------------------------------------------------------- questions
add(T('S19_NAME'), T('S19_NAME'), 75, f"""
<h2 class="headline">{T('S19_HEAD')}</h2>
{table(cells('S19_TH'), rows('S19', 7), 'comparison h7 qa14 qa16')}
{band('S19_BAND')}
""",
    """마지막으로 여쭙고 싶은 것들입니다. 먼저 현장에서 가장 자주 만나시는 비규격이나 파손 팔레트, 예외 상황이 무엇인지, 그중 저희가 먼저 다뤄야 할 것을 골라 주실 수 있을지 여쭙고 싶습니다. 둘째, 거리가 멀어 저희가 현장을 직접 찾아뵙기 어려워서, 비규격 팔레트 실물이나 축소 시료, 또는 3D 스캔이나 사진과 치수를 보내 주실 수 있을지입니다. 셋째, 앞에서 범용이라고 말씀드린 구성 요소 가운데 회사 차량에 먼저 붙여 보고 싶으신 것이 있는지입니다. 그다음은 시연 관련입니다. 실차 시연을 일자 배치처럼 단순한 시나리오부터 해도 될지, 하역 보정용 LiDAR 높이 표지를 실제 하역 구역에 둘 수 있을지, 시연용 컨베이어의 실제 높이와 저희 차의 승강 상한에 맞춰 높이를 줄여도 될지 여쭙니다. 마지막으로 과제 이후에도 이어서 협력할 방향을 함께 논의할 수 있으면 좋겠습니다. 이상으로 발표를 마치겠습니다. 질문 있으시면 해 주시기 바랍니다.""",
    [(W08, '시연 시나리오 메일(2026-10-19)의 컨베이어 높이; Gemini 335 카메라 대여는 회사가 해 주기로 해 질문에서 뺌(총괄 전달, 2026-12-03)'),
     (f'{ROBOT} PR #99', '하역 칸 LiDAR 높이 표지 — 실차 현장 설치는 리보틱스 확인 사항')],
    '표: 리보틱스에 확인할 사항', '질의응답')


TITLE = '최종 발표 · 리보틱스 2차 미팅'


def build():
    total = sum(s['seconds'] for s in slides)
    sections = []
    script = [f'# {TITLE} · 발표 원고', '',
              f'{len(slides)}장 · 시간 배분 합계 {total//60}분 {total%60}초(팀원이 운용 콘솔 장 뒤에 넣는 군집 제어 장 제외). 쪽별 배정 시간은 발표 연습 후 조정한다.', '',
              '기준일: 2026-12-09. 소프트웨어 장은 Isaac 시뮬레이션 결과, 하드웨어 장은 실제 장비 · 설계 렌더 · 실차 사진과 영상이다. 원고는 발표자 문체(합니다체)로 썼고, (전환)은 다음 쪽으로 넘기는 자리다.', '']
    elapsed = 0
    for i, s in enumerate(slides, 1):
        title = s['title'] if i == 1 else f"{i - 1:02d}  {s['section']} · {s['title']}"
        source_lines = '\n'.join(f'{label}: {url}' for url, label in s['sources'])
        notes = (f"권장 {s['seconds']}초\n\n{s['notes']}\n\n"
                 f"[Sources]\n{s['foot']}\n{source_lines}\n[/Sources]")
        if i == 1:
            component = (f'<x-import component-from-global-scope="UOSSlideDS.TitleSlide" '
                         f'hint-size="100%,100%" title="{escape(title, quote=True)}" '
                         f'subtitle="팔레트 핸들링 경로 생성 및 제어"></x-import>'
                         f'<img class="partner-mark" src="assets/riibotics-logo.png" alt="Riibotics">')
        else:
            component = (f'<x-import component-from-global-scope="UOSSlideDS.ContentSlide" '
                         f'hint-size="100%,100%" title="{escape(title, quote=True)}">'
                         f'<div class="slide-body">{s["body"]}</div></x-import>')
        section_class = ' class="title-section"' if i == 1 else ''
        sections.append(
            f'<section{section_class} '
            f'data-label="{escape(s["label"], quote=True)}" data-screen-label="{i:02d}" '
            f'data-duration="{s["seconds"]}" data-speaker-notes="{escape(notes, quote=True)}" '
            f'style="background:#fff">\n{component}\n</section>')
        end = elapsed + s['seconds']
        script += [f'## {i}쪽 · {s["label"]} ({elapsed//60:02d}:{elapsed%60:02d}–{end//60:02d}:{end%60:02d}, {s["seconds"]}초)',
                   '', s['notes'], '']   # no [Sources] blocks in the script (user, 2026-10-14)
        elapsed = end
    html = f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{TITLE}</title>
<link rel="icon" href="data:,">
<script src="vendor/react.production.min.js"></script><script src="vendor/react-dom.production.min.js"></script><script src="./support.js"></script></head>
<body><x-dc><helmet><meta name="viewport" content="width=device-width, initial-scale=1"><title>{TITLE}</title>
<link rel="stylesheet" href="vendor/uos-slide-template/fonts/fonts.css"><link rel="stylesheet" href="vendor/uos-slide-template/_ds_bundle.css"><link rel="stylesheet" href="vendor/uos-slide-template/styles.css"><link rel="stylesheet" href="deck.css"><script src="vendor/uos-slide-template/_ds_bundle.js"></script></helmet>
<x-import component-from-global-scope="deck-stage" from="./deck-stage.js" width="1280" height="720" hint-size="100%,100%">
''' + '\n\n'.join(sections) + '\n</x-import></x-dc></body></html>\n'
    revision = sha256((ROOT/'deck.css').read_bytes()).hexdigest()[:12]
    html = html.replace('"deck.css"', f'"deck.css?v={revision}"')
    (ROOT/'index.html').write_text(html, encoding='utf-8')
    (ROOT/'SCRIPT.md').write_text('\n'.join(script), encoding='utf-8')
    (ROOT/'slide-metadata.json').write_text(
        json.dumps([{k: v for k, v in s.items() if k not in ('body', 'section')} for s in slides],
                   ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Built {len(slides)} slides; timing {elapsed}s; '
          f'Korean script {sum(len(s["notes"]) for s in slides)} characters.')


if __name__ == '__main__':
    build()
