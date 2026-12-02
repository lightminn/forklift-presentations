"""Build the Riibotics second-meeting UOS web deck (week 14-1) and its Korean speaker script.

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
    'S02_HEAD': '시연 시나리오 4종 자율 완주, 메인보드 제작을 마치고 모터 벤치 시험 중',
    'S02_TH': '항목 | 중간 미팅 | 현재',
    'S02_R1': '시연 시나리오 | 접근 상황 A–D (단일 팔레트) | 5종 중 4종 자율 완주 (컨베이어 제외)',
    'S02_R2': '운반 임무 | 팔레트 1개 하역 후 복귀 | 초기 위치 추정 후 3개 연속 이송',
    'S02_R3': '팔레트 인식 | 규격 치수 기반 기하 규칙 | 인스턴스 분할 · 치수 정합 · 선반 구별',
    'S02_R4': '운용 콘솔 | 원격 감시 · 조종 위주 | 작업 대기열 · 상태 경보 · 실적 요약',
    'S02_R5': '하드웨어 | 구동 보드 설계 중 | 메인보드 V1.0 제작 · 모터 벤치 시험',
    'S02_BAND': '(없음)',
    'S03_NAME': '운반 임무 전체',
    'S03_HEAD': '초기 위치 추정부터 팔레트 3개 연속 이송 · 복귀까지 자율 수행',
    'S03_CAP1': '사전 지도 기반 초기 위치 추정 후 팔레트 1개 이송 (상부 시점)',
    'S03_CAP2': '일자 배치 팔레트 3개 연속 이송 및 출발점 복귀 (상부 시점)',
    'S03_TH': '단계 | 내용',
    'S03_R1': '초기 위치 · 인식 | LiDAR 사전 지도 정합, 카메라 인식',
    'S03_R2': '접근 · 삽입 | 전 · 후진 장애물 회피 경로로 포크 삽입',
    'S03_R3': '적재 · 하역 · 복귀 | 팔레트 3개 연속 이송 후 출발점 복귀',
    'S03_R4': '위치 추정 | 전 구간 오도메트리를 SLAM으로 보정',
    'S03_BAND': '실측 차체 모델에 RGB-D 카메라와 2D LiDAR를 적용해 개입 없이 466 s 만에 완주했습니다',
    'S04_NAME': '시연 시나리오 5종',
    'S04_HEAD': '시연 시나리오 5종 중 4종 자율 완주, 컨베이어는 포크 높이 제약',
    'S04_TH': '시나리오 | 내용 | 결과',
    'S04_R1': '좁은 통로 rack | 양쪽 rack 바닥 칸 팔레트 반출 · 이송 | 무작위 배치 10종 모두 완주',
    'S04_R2': '컨베이어 이송 | 컨베이어 간 이송 (축소 높이 0.37 m) | 불가 (포크 0.32 m < 0.37 m)',
    'S04_R3': '일자 배치 | 일자 배치 팔레트 3개 하역 구역 이송 | 3개 연속 이송 완주',
    'S04_R4': '랜덤 배치 | 초기 틀어짐 10° 이내 팔레트 이송 | 3개 연속 이송 완주',
    'S04_R5': '트레일러 | 좌우 벽이 막힌 트레일러 내부 반출 | 반출부터 하역까지 완주',
    'S04_BAND': '실제 지게차(2.8 × 1.13 m) 대비 개발 차량 크기로 시연 환경을 축소해 검증했습니다 (길이 0.52배 · 폭 0.56배)',
    'S05_NAME': '팔레트 연속 이송',
    'S05_HEAD': '인식 · SLAM 연동으로 팔레트 3개 연속 이송 8회 중 7회 무접촉 완주',
    'S05_TH': '배치 | 중간 미팅 무렵 | 현재',
    'S05_R1': '일자 배치 | 단일 이송 5회 중 2회 | 3개 연속 4회 중 4회',
    'S05_R2': '랜덤 배치 | 단일 이송 4회 중 1회 | 3개 연속 4회 중 3회',
    'S05_R3': '전체 | 팔레트별 개별 실행 | 8회 중 7회 완주 · 금지 접촉 0',
    'S05_BAND': '랜덤 배치의 남은 실패 1회는 두 번째 팔레트 앞 재관측 단계에서 정지한 사례입니다',
    'S06_NAME': '트레일러 내부 반출',
    'S06_HEAD': '적재 직후 직진 후진으로 트레일러 입구 이탈 후 하역까지 완주',
    'S06_TH': '항목 | 내용',
    'S06_R1': '기존 문제 | 벽으로 막힌 입구 내 선회 중 걸려 정지',
    'S06_R2': '개선 방법 | 경로 계획 전 약 0.35 m 직진 후진 이탈',
    'S06_R3': '검증 결과 | 트레일러 반출부터 하역까지 5회 모두 완주',
    'S06_BAND': '(없음)',
    'S07_NAME': '좁은 통로 rack 경로 개선',
    'S07_HEAD': '전환 직전 짧은 곡선에 비용을 추가해 경로 재계획 절반 감소',
    'S07_TH': '항목 | 개선 전 | 개선 후',
    'S07_R1': '전환 직전 60 cm 미만 곡선 | 90개 | 18개',
    'S07_R2': '운반 중 경로 재계획 | 16회 | 8회',
    'S07_R3': '무작위 통로 배치 10종 | 9종 완주 | 10종 완주 (순응 타이어)',
    'S07_BAND': '개선 후 10종 완주만 순응 타이어를 적용한 기본 설정 결과이며, 나머지 값은 적용 전 차체 모델 기준입니다',
    'S08_NAME': '하역 위치 정확도',
    'S08_HEAD': '연속 이송 하역 82건 모두 판정선(80 mm) 이내, 중앙값 14.7 mm',
    'S08_TH': '항목 | 값',
    'S08_R1': '평가 대상 | 연속 이송 하역 82건 (수평 거리 오차)',
    'S08_R2': '중앙값 · p90 | 14.7 mm · 33.1 mm',
    'S08_R3': '최대 오차 · 판정선 | 43.9 mm (80 mm 이내 전부 통과)',
    'S08_R4': '위치 보정 | 하역 구역 LiDAR 표지 스캔 정합',
    'S08_BAND': '하역 구역 표지는 시뮬레이션에 배치한 기준물이며, 실제 현장 설치 가능 여부는 마지막 장에서 여쭙겠습니다',
    'S09_NAME': 'LiDAR 위치 추정',
    'S09_HEAD': '113 m 주행 위치 오차 최대 7.1 cm, 초기 위치 오인식 0곳',
    'S09_TH': '시험 | 조건 | 결과',
    'S09_R1': '주행 위치 오차 | 사전 지도 기반 약 113 m 주행 | 최대 7.1 cm (p90 3.3–5.3 cm)',
    'S09_R2': '환경 변화 내성 | 지도에 없는 상자를 통로에 추가 | 위치 오차 악화 없음',
    'S09_R3': '초기 위치 추정 | 별도 공장 배치 83곳 · 위치 미지정 | 67곳(81 %) 성공 · 오인식 0곳',
    'S09_BAND': '반복 구조 구역은 운용자가 후보 중 선택하며, 실차는 등록된 시작 위치에서 출발하는 것이 기본입니다',
    'S10_NAME': '다중 팔레트 인식과 추적',
    'S10_HEAD': '인스턴스 분할과 규격 정합으로 다중 팔레트 중 대상 선택 · 추적',
    'S10_CAP1': '선택된 대상 팔레트를 추적하며 접근하는 과정 (카메라 시점)',
    'S10_CAP2': '선택된 대상 팔레트로 접근하는 주행 경로 (상부 시점)',
    'S10_TH': '단계 | 방법',
    'S10_R1': '인스턴스 분할 | 합성 8,160장면 YOLO 분리 · 재현율 98.6 %',
    'S10_R2': '규격 치수 정합 | 분리된 깊이 영역에 EPAL 6 규격 정합',
    'S10_R3': '대상 선택 · 추적 | 지시 구역 내 다중 프레임 추적 (뒤바뀜 0)',
    'S10_BAND': '다중 프레임 자세 오차는 1.3–1.5 m 거리에서 20 mm · 2° 이내이며, 대상이 모호하면 콘솔에서 운용자가 선택합니다',
    'S11_NAME': '밑판 없는 팔레트와 선반',
    'S11_HEAD': '양 옆면 구조 검사로 밑판 없는 팔레트는 적재, 선반은 삽입 거부',
    'S11_CAP1': '양 옆면 블록 확인 후 밑판 없는 팔레트 적재 · 이송',
    'S11_CAP2': '선반을 팔레트로 오인하지 않고 삽입을 거부하는 장면',
    'S11_TH': '대상 | 판단 근거 | 결과',
    'S11_R1': '일반 팔레트 (EPAL 6) | 양 옆면 블록 줄 확인 | 옆면 확인 후 이송 완주',
    'S11_R2': '밑판 없는 팔레트 | 양 옆면 블록 줄 확인 (밑판 무관) | 옆면 확인 후 이송 완주',
    'S11_R3': '선반 | 원거리 받침 구조 미확인 | 거부 (삽입 시도 0)',
    'S11_BAND': '옆면 구조 확인 시 팔레트당 이송 주기는 73–86 s (약 50 %) 늘지만 자율 동작 확보 후 줄입니다',
    'S12_NAME': '운용 콘솔 관제 기능',
    'S12_HEAD': '상용 FMS 7종을 분석해 작업 대기열 · 상태 경보 · 실적 요약 구현',
    'S12_CAP1': '작업 대기열로 잔여 팔레트 일괄 등록과 재개 · 일시정지 제어',
    'S12_CAP2': '제어 연결 · 센서 · 위치 · 구동 허가 상태 감시와 이상 경보',
    'S12_CAP3': '임무 완료 · 실패 · 취소 건수와 팔레트별 처리 실적 요약',
    'S12_BAND': '같은 운용 콘솔로 Isaac 시뮬레이션 차량과 실제 개발 차량을 함께 제어합니다',
    'S13_NAME': '실차 시스템 구성',
    'S13_HEAD': '시뮬레이션 소프트웨어는 Jetson에, 모터 제어는 자체 메인보드에 탑재',
    'S13_TH': '구성 | 장치 | 역할',
    'S13_R1': '전원 | 12 V 배터리 · 메인보드 전원부 | 모터 12 V · 보드 5 V · Jetson 19 V',
    'S13_R2': '상위 제어 | Jetson Orin Nano Super | 인식 · 위치 · 경로 (시뮬 SW 탑재)',
    'S13_R3': '하위 제어 | 메인보드 V1.0 (STM32H743 · USB) | 속도 · 조향 · 승강 제어, 두절 정지',
    'S13_R4': '구동 | DRV8244 × 4 · 모터 · 엔코더 각 4 | 후륜 MT6701 · 조향 · 승강 KTH7801',
    'S13_R5': '센서 | D435i · RPLIDAR A2M12 | 팔레트 깊이 인식 · 2D SLAM',
    'S13_BAND': 'D435i는 Gemini 335Le와 같은 스테레오 깊이 방식이며, 팀 사용 경험과 ROS 2 자료를 고려해 선정했습니다',
    'S14_NAME': '메인보드 V1.0 제작',
    'S14_HEAD': '릴레이 제어기를 대체할 메인보드 V1.0 제작 및 펌웨어 · 통신 검증',
    'S14_CAP1': '메인보드 V1.0 3D 조립 형상 (114.2 × 91.6 mm)',
    'S14_CAP2': '메인보드 V1.0 PCB 배치도',
    'S14_TH': '항목 | 내용',
    'S14_R1': '보드 구성 | STM32H743 · DRV8244 × 4 · 12/5/19 V 전원',
    'S14_R2': '부속 보드 | MT6701 · KTH7801 엔코더 · LVDS 변환 보드',
    'S14_R3': '조립 · 펌웨어 | 11월 24일 조립 완료, 펌웨어 탑재 · 검증 통과',
    'S14_R4': '통신 검증 | 30 s 연속 통신 누락 0 · 왕복 최대 9.14 ms',
    'S14_BAND': '비상정지는 콘솔과 통신 끊김 감지로 처리하며, 메인보드 V1.0을 최종판으로 실차에 탑재합니다',
    'S15_NAME': '실물 장비 연동 시험',
    'S15_HEAD': 'Jetson · STM32 · D435i 연동과 실시간 주기 안정성 확인',
    'S15_TH': '장비 | 확인 방법 | 결과',
    'S15_R1': 'STM32H743 ↔ Jetson | 600 s 연속 통신 시험 | 누락 0 · 왕복 최대 10.26 ms',
    'S15_R2': 'Jetson Orin Nano | 6코어 최대 부하 5분 (20 ms 주기) | 간격 최대 29.6 ms (기준 80 ms)',
    'S15_R3': 'RealSense D435i | Jetson 연결 후 2분 기록 | 자이로 400 Hz · 가속도 200 Hz',
    'S15_R4': 'RPLIDAR A2M12 | 연결 시험 | 시험 전',
    'S15_BAND': '11월 17일 기준 확인 결과이며, D435i의 관성 센서 출력은 실차 SLAM 방향 보정에 활용할 예정입니다',
    'S16_NAME': '모터 벤치 구동 시험',
    'S16_HEAD': '메인보드 V1.0으로 조향 위치 · 바퀴 고속 회전 · 4 A 전류 제한 검증',
    'S16_CAP1': '운용 콘솔의 모터 벤치 화면 (축 · 모드 설정 및 엔코더 · 전류 그래프)',
    'S16_TH': '시험 | 조건 | 결과',
    'S16_R1': '조향 위치 제어 | 0.5 회전 거리 정지 · 10 s 유지 (KTH7801) | 출력 차단 2,055 카운트(목표 2,048) · 유지 끝 오차 0',
    'S16_R2': '바퀴 고속 회전 | 듀티 1.0 · 무부하 12 V (MT6701) | 모터축 199.9 rev/s (바퀴 15.6 rad/s)',
    'S16_R3': '구속 전류 제한 | 위치 유지 중 축 구속 (4 A 제한) | 12.9 s 유지 · 고장 0 · 제자리 복귀',
    'S16_R4': '바퀴 속도 제어 | 엔코더 기반 PI 속도 제어 | 12월 2일 구현 후 시험 중',
    'S16_BAND': '차체 장착 전 단품 시험 결과이며, 바퀴 속도 PI 제어는 바닥 주행 제어에 적용할 예정입니다',
    'S17_NAME': '3D 프린트 기구 부품',
    'S17_HEAD': '제어기 적층 거치대와 모터 엔코더 · 자석 마운트를 3D 프린트로 제작',
    'S17_CAP1': 'Jetson · 메인보드 걸쇠 거치대와 80 mm 냉각 팬 조립',
    'S17_CAP2': 'RS-550 모터용 엔코더 마운트 (자석–칩 간격 약 1 mm)',
    'S17_CAP3': '조향축 자석 캡 공차 시험품 3종 (10.2 · 10.35 · 10.5 mm)',
    'S17_BAND': 'Bambu Lab 프린터로 1차 출력과 조립 맞춤을 확인해 거치대와 KTH7801 마운트 걸쇠를 개정했습니다',
    'S18_NAME': '개발 현황과 남은 일정',
    'S18_HEAD': '시뮬레이션과 보드 검증을 마치고 12월 중 실차 운반 임무로 전환',
    'S18_TH': '시기 | 소프트웨어 | 하드웨어',
    'S18_R1': '10월 중순–11월 (완료) | 시연 4종 · 학습 인식 · 콘솔 관제 | 메인보드 제작 · 펌웨어 · 장비 연동',
    'S18_R2': '12월 초 (진행 중) | 시뮬레이션 스택을 실차 입력에 연결 | 모터 벤치 마무리 · 기구 장착',
    'S18_R3': '12월 중 (예정) | 실차 위치 추정(LiDAR) · 실차 운반 임무 | 실차 바닥 주행 시험',
    'S18_BAND': '(없음)',
    'S19_NAME': '확인 요청 사항',
    'S19_HEAD': '실차 시연 범위와 현장 환경, 추가 협력 방향을 여쭙니다',
    'S19_TH': '항목 | 질문',
    'S19_R1': '실차 시연 범위 | 실차 시연은 일자 배치처럼 단순한 시나리오부터 진행해도 될까요?',
    'S19_R2': '하역 구역 표지 | 하역 보정용 LiDAR 높이 표지를 실제 현장 하역 구역에 설치할 수 있나요?',
    'S19_R3': '컨베이어 높이 | 포크 높이(최대 0.32 m)에 맞춰 컨베이어 높이를 낮추거나 시나리오에서 빼도 될까요?',
    'S19_R4': '현장 자료 · 센서 | 현장 자료 공유와 Gemini 335 시리즈 카메라 대여가 가능할까요?',
    'S19_R5': '후속 협력 방향 | 과제 이후 협력 방향을 논의할 수 있을까요?',
    'S19_BAND': '(없음)',
    'S08_CH_TITLE': '연속 이송 하역 오차 분포 (82건 · 5 mm 구간)',
    'S08_CH_X': '하역 수평 거리 오차 (mm)',
    'S08_CH_Y': '하역 수 (건)',
    'S08_CH_LINE': '성공 판정선 80 mm',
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
{thumb_table(cells('S02_TH'), rows('S02', 5), [('th_aisle.jpg', '좁은 통로 rack 장면 상부 시점'), ('th_line.jpg', '일자 배치 연속 이송 장면 상부 시점'), ('th_recog.jpg', '지게차 카메라에 보이는 여러 팔레트'), ('th_console.jpg', '운용 콘솔 작업 대기열 화면'), ('th_board.jpg', '메인보드 3D 렌더')], 'sum14')}
{band('S02_BAND')}
""",
    """먼저 중간 미팅 이후 달라진 것을 한 장으로 정리했습니다. 첫째, 미팅 뒤에 보내 주신 시연 시나리오 다섯 가지 가운데 네 가지를 Isaac 시뮬레이션에서 끝까지 자율로 수행합니다. 둘째, 팔레트 하나를 옮기던 단일 임무가 이제는 시작 위치를 스스로 찾고 팔레트 세 개를 사람 개입 없이 이어서 옮기는 연속 이송이 되었습니다. 셋째, 팔레트 인식은 학습 모델로 여러 팔레트를 나눠 보고 대상을 골라 추적하며, 밑판 없는 팔레트는 집고 선반은 거부합니다. 넷째, 운용 콘솔에 작업 대기열과 장비 상태, 실적 요약을 넣었습니다. 다섯째, 하드웨어는 메인보드를 제작해 펌웨어를 올리고 실제 모터를 돌려 보는 단계까지 왔습니다. 순서대로 말씀드리겠습니다. (전환)""",
    [('이 저장소 week-07-1', '중간 미팅 때 상태(01 장 표)'), (CTS, '연속 이송'), (BDS, '밑판 구조 검사'), (ARRIVE, '메인보드 V1.0 제작 · 첫 굽기'),
     ('썸네일', '뒤 장 영상 · 그림의 한 프레임을 자름(th_*.jpg)')],
    '표: 중간 미팅 때와 지금, 썸네일은 뒤 장의 영상 · 그림', '요약')

# ----------------------------------------------------------------- whole mission
add(T('S03_NAME'), T('S03_NAME'), 60, f"""
<h2 class="headline">{T('S03_HEAD')}</h2>
<div class="ms14 grow">
{video('r02_reloc.mp4', '위에서 본 공장 홀. 아무 곳에 놓인 지게차가 잠시 서 있다가 위쪽 팔레트로 가서 집은 뒤 아래쪽 하역 칸에 내려놓음', T('S03_CAP1'), 'shot ms14a')}
{video('t03_queue.mp4', '위에서 본 일자 배치 장면. 왼쪽 흰 구역의 팔레트 세 개를 하나씩 집어 오른쪽 하역 칸의 초록 원 자리에 차례로 내려놓음', T('S03_CAP2'), 'shot ms14b')}
<div class="stack ms14r">
{table(cells('S03_TH'), rows('S03', 4), 'comparison h7 flow14')}
{lgd(*PATHS)}
</div>
</div>
{band('S03_BAND')}
""",
    """운반 임무 전체를 먼저 보여 드리겠습니다. 왼쪽 영상은 위치를 알려 주지 않은 채 지게차를 켠 장면입니다. 지게차가 LiDAR로 본 주변을 미리 만든 지도에 맞춰 자기 위치를 스스로 찾고 출발합니다. 오른쪽 영상은 일자로 놓인 팔레트 세 개를 하역 구역으로 차례로 옮기는 장면입니다. 카메라로 팔레트를 인식하고, 장애물을 피하는 경로로 접근해 포크를 넣고, 들어 올려 운반한 뒤 하역하고, 다음 팔레트로 갑니다. 이동하는 동안 위치는 바퀴 오도메트리를 LiDAR SLAM으로 계속 보정합니다. 세 개를 옮기고 출발점으로 돌아오기까지 사람이 손대지 않았습니다. (전환)""",
    [(W11, '02 장 r02_reloc(잡 17491 d11_reloc_auto, 위치 확정 뒤 P-1:D-1 done) · 03 장 t03_queue(잡 17491 d11_queue_line, 세 임무 done, 시뮬 466 s) — 출처 · 편집은 week-11 SOURCES.md'),
     (CTS, '연속 이송 흐름(preparing → observe → approach → insert → lift → transport → lower → withdraw → return_home)')],
    '영상: Isaac Sim 탑뷰 (11주차 렌더 재사용)', '요약')

# ----------------------------------------------------------------- five scenarios
add(T('S04_NAME'), T('S04_NAME'), 70, f"""
<h2 class="headline">{T('S04_HEAD')}</h2>
{thumb_table(cells('S04_TH'), rows('S04', 5), [('th_aisle.jpg', '좁은 통로 rack 장면'), (None, ''), ('th_line.jpg', '일자 배치 장면'), ('th_random.jpg', '랜덤 배치 장면'), ('th_trailer.jpg', '트레일러 장면')], 'sc14')}
{band('S04_BAND')}
""",
    """미팅 뒤에 보내 주신 시연 시나리오 다섯 가지입니다. 실제 지게차 크기 2.8 곱하기 1.13미터에 대해 개발 차량 크기 비율로 환경을 줄였고, 길이 방향 0.52배, 폭 방향 0.56배입니다. 좁은 통로 rack, 일자 배치, 랜덤 배치, 트레일러의 네 가지는 Isaac에서 인식부터 하역까지 자율로 마쳤습니다. 컨베이어 사이 이송은 줄이면 컨베이어 높이가 약 0.37미터인데, 개발 차량의 포크 중심을 가장 높이 올려도 0.32미터라 닿지 않습니다. 이 부분은 마지막에 여쭙겠습니다. 각 장면은 다음 장들에서 보여 드리겠습니다. (전환)""",
    [(W08, '리보틱스 시연 시나리오 5종 · 축척 0.52 / 0.56 · 컨베이어 불가(포크 중심 최대 0.32 m vs 축소 0.365–0.39 m)'),
     (CTS, '일자 · 랜덤 배치 연속 이송'), (W11, '트레일러 5/5'), (W12, '좁은 통로 무작위 배치 10가지 완주(순응 타이어 적용 뒤)')],
    '표: 리보틱스 시연 시나리오별 결과 (Isaac 시뮬레이션), 썸네일은 뒤 장 영상의 한 프레임', '소프트웨어')

# ----------------------------------------------------------------- continuous transport
add(T('S05_NAME'), T('S05_NAME'), 50, f"""
<h2 class="headline">{T('S05_HEAD')}</h2>
<div class="vt14 grow">
{video('l06_prebuilt_map.mp4', '위에서 본 랜덤 배치 장면. 왼쪽 적재 구역에 흩어진 팔레트 세 개를 차례로 집어 오른쪽 하역 구역의 세 칸에 내려놓음', None, 'shot vt14v')}
<div class="stack vt14r">
{table(cells('S05_TH'), rows('S05', 3), 'comparison h7 ct14')}
{lgd(*PATHS)}
</div>
</div>
{band('S05_BAND')}
""",
    """연속 이송입니다. 영상은 랜덤 배치로, 처음 놓인 방향이 조금씩 다른 팔레트 세 개를 하나씩 집어 하역 구역에 내려놓습니다. 카메라 인식과 SLAM을 모두 켠 실제 운용 구성입니다. 중간 미팅 무렵에는 같은 구성으로 팔레트 하나를 옮기는 것도 일자 배치에서 다섯 번 중 두 번, 랜덤 배치에서 네 번 중 한 번만 끝까지 갔습니다. 지금은 한 번 실행으로 세 개를 이어서 옮기고, 일자 배치는 네 번 모두, 랜덤 배치는 네 번 중 세 번 사람 개입 없이 마쳤습니다. 남은 한 번은 두 번째 팔레트 앞에서 다시 관측하는 단계에서 멈춘 경우입니다. 모든 실행에서 포크와 팔레트의 금지 접촉은 없었습니다. (전환)""",
    [(CTS, '운영 팔 O6 · O0 각 4 세션(line_m · random_m × seed 0 · 1): O0 4/4, O6 3/4 세 임무 완주, 남은 실패 O6 random_m s0 근접 캡처; 팔을 합친 비율은 쓰지 않음(문서 규칙) — 화면은 11주차 03 장과 같은 집계'),
     (W08, '중간 미팅 무렵 riib 장면 팔레트 하나 임무: 일자 2/5, 랜덤 1/4'),
     (W09, '영상 l06_prebuilt_map(미리 만든 지도 위 random_m 세 임무) — 출처 · 편집은 week-09 SOURCES.md')],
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
add(T('S07_NAME'), T('S07_NAME'), 50, f"""
<h2 class="headline">{T('S07_HEAD')}</h2>
<div class="cu12 cu14 grow">
<figure class="shot vw12"><div class="vbox12"><video class="media" src="assets/s07_cusp.mp4" poster="assets/s07_cusp_poster.jpg" autoplay loop muted playsinline aria-label="좁은 통로 장면을 위에서 본 두 영상. 위는 개선 전 계획으로 팔레트를 꺼낸 직후 짧은 곡선에서 앞뒤로 여러 번 움직이며 다시 계획함. 아래는 개선한 계획으로 더 긴 곡선으로 빠져나와 한 번에 운반함"></video>
<span class="vl12 top">{LEG['top']}</span><span class="vl12 bot">{LEG['bottom']}</span></div></figure>
<div class="stack cu12r">
{table(cells('S07_TH'), rows('S07', 3), 'comparison h7 ct12')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}
</div>
</div>
{band('S07_BAND')}
""",
    """좁은 통로 rack 장면입니다. 개발 차량은 조향각이 약 15도라 회전 반경이 커서, 좁은 통로에서는 전진과 후진을 여러 번 바꿔야 합니다. 방향을 바꾸기 바로 직전에 60센티미터도 안 되는 짧은 곡선이 있으면 자세를 맞출 거리가 모자라 어긋나기 쉽고, 어긋나면 멈춰서 경로를 다시 계획해야 했습니다. 그래서 경로를 고를 때 이런 짧은 곡선이 든 경로에 비용을 더 줘서 직선이나 긴 구간을 고르게 했습니다. 위가 개선 전, 아래가 개선 후입니다. 무작위로 만든 통로 배치 10가지에서 짧은 곡선이 90개에서 18개로, 운반 중 다시 계획한 횟수가 16번에서 8번으로 줄었습니다. 차체 물리 모형을 무게에 눌리는 순응 타이어로 바꾼 뒤에는 10가지 모두 완주합니다. (전환)""",
    [(ACS, '2 절: aisle_rack seed 0–9, 결정 모드; 짧은 곡선 cusp 다리 90 → 18, 운반 재계획 16 → 8, 완주 9 = 9(순응 타이어 전); aisle_rack 한정 기본 켬(#566)'),
     (W12, '07 장: 순응 타이어 적용 지금 기본 설정 10/10 완주(잡 19892 · 19898), 영상 s07_cusp — 출처 · 편집은 week-12 SOURCES.md')],
    '영상: Isaac Sim 탑뷰 (12주차 렌더 재사용, 8배속), 위 개선 전 · 아래 개선 후', '소프트웨어')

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
add(T('S09_NAME'), T('S09_NAME'), 55, f"""
<h2 class="headline">{T('S09_HEAD')}</h2>
<div class="rel12 grow">
<div class="map12">
{img('s06_map.png', 'SLAM으로 만든 홀 지도. 검은 벽과 회색 짐 더미 사이에 출발점이 색 점으로 찍혀 있음. 초록 점이 대부분이고, 파란 점 두 개, 빨간 점 14개는 지도 아래쪽 절반에 있음', None, 'shot mapf12')}
<div class="maplg12">{lgd(('dot', MAP_GREEN, LEG['map_green']), ('dot', MAP_BLUE, LEG['map_blue']), ('dot', MAP_RED, LEG['map_red']))}</div>
</div>
<div class="stack">{table(cells('S09_TH'), rows('S09', 3), 'comparison h7 lc14')}</div>
</div>
{band('S09_BAND')}
""",
    """위치 추정은 짧게 말씀드리겠습니다. 미리 만든 지도 위에서 위치를 추정하며 약 113미터를 주행했을 때, 제어에 실제로 쓴 위치의 오차가 주행 중 상위 10퍼센트 경계로 3.3에서 5.3센티미터, 가장 클 때 7.1센티미터였습니다. 같은 주행을 바퀴 오도메트리만으로 계산하면 0.55에서 0.82미터까지 벌어집니다. 지도에 없는 상자를 통로에 더 놓아도 오차는 나빠지지 않았습니다. 시작 위치 찾기는 개발에 쓰지 않은 공장 배치 83곳에서, 어디인지 알려 주지 않고 켰을 때 67곳에서 스스로 찾았고, 잘못 찾은 곳은 없었습니다. 지도의 빨간 점처럼 같은 모양의 짐이 반복되는 구역에서는 후보가 여럿이라 운용자가 고릅니다. 실제 차량은 지도에 등록해 둔 정해진 시작 자리에서 출발하는 것을 기본으로 합니다. (전환)""",
    [(SLAC, '요약 4.1: N · O 각 8 세션, 적용 위치 p90 3.3–5.3 cm · 최대 4.2–7.1 cm, 오도메트리만 최대 0.55–0.82 m; 4.2 상자 추가(O) 영향 안 보임 8/8'),
     (ROM, '같은 지도 · 출발 목록 83: 제자리 67(80.7 %), 이동 뒤 2, 틀린 확정 0'),
     (W12, '06 장 지도 s06_map.png(make_map.py) 재사용 — 출처는 week-12 SOURCES.md')],
    '그림: SLAM 지도 위 출발점별 결과, 표: 위치 추정 시험 (Isaac 시뮬레이션)', '소프트웨어')

# ----------------------------------------------------------------- multiple pallets
add(T('S10_NAME'), T('S10_NAME'), 60, f"""
<h2 class="headline">{T('S10_HEAD')}</h2>
<div class="rc14 grow">
{video('dk10_cam.mp4', '지게차 카메라 시점. 여러 팔레트가 보이는 장면에서 대상 팔레트로 다가감', T('S10_CAP1'), 'shot rc14a')}
{video('dk10_top.mp4', '같은 실행을 위에서 본 장면. 흩어진 팔레트 가운데 하나로 접근해 집음', T('S10_CAP2'), 'shot rc14b')}
<div class="stack rc14r">{table(cells('S10_TH'), rows('S10', 3), 'comparison h7 rct14')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}</div>
</div>
{band('S10_BAND')}
""",
    """팔레트 인식입니다. 현장에는 팔레트가 여러 개 나란히 놓이고 색과 배경도 다양합니다. 중간 미팅 때의 방식은 팔레트가 하나라고 보고 규격 치수로 포켓을 찾았기 때문에, 팔레트 두 개가 붙어 있으면 포켓과 팔레트 사이 틈을 포켓으로 잘못 잡을 수 있었습니다. 그래서 세 단계로 바꿨습니다. 먼저 Isaac에서 색과 조명을 무작위로 바꾼 8,160 장면으로 학습한 YOLO 인스턴스 분할 모델이 팔레트를 하나씩 나눕니다. 다음으로 나눈 팔레트마다 깊이 영상에 규격 치수를 맞춰 포켓 위치와 방향을 구합니다. 마지막으로 작업 지시가 정한 구역 안에서 대상을 고르고, 주행하는 동안 여러 프레임에 걸쳐 같은 팔레트를 계속 추적합니다. 지시가 없으면 접근할 수 있는 가장 가까운 팔레트를 고르고, 애매하면 운용 콘솔에서 운용자가 고릅니다. 왼쪽이 지게차 카메라, 오른쪽이 같은 실행을 위에서 본 장면입니다. (전환)""",
    [(f'{ROBOT} PR #57 (6853ca1)', '학습 제안기: YOLO11s-seg, Isaac 합성 8,160 장면(색 · 조명 무작위), dev 팀 잡음 재현율 98.6 %'),
     (f'{ROBOT} PR #51 (531f92f)', '추적 · 융합 evaluation_i: 정체 오류 0, 유지 98.8 %, 융합 20 mm · 2° 거리 1.3–1.5 m (oracle 기하 · CPU 리그)'),
     (f'{ROBOT} docs/design/2026-10-15-pallet-recognition-generality.md', '대상 선택 = 작업 지시 구역 + 자율 보완(가장 가까운 접근 가능), 애매하면 콘솔 선택'),
     (RENDER, 'dk_epal_random_1_s0: riib random_1, learned 원거리 인식 · SLAM · BOTTOM_DECK=auto, --robot-camera · VIEWS=quarter,chase')],
    '영상: Isaac Sim 지게차 카메라와 상부 시점 (이번 렌더)', '소프트웨어')

# ----------------------------------------------------------------- bottomless pallet / shelf
add(T('S11_NAME'), T('S11_NAME'), 60, f"""
<h2 class="headline">{T('S11_HEAD')}</h2>
<div class="rc14 grow">
{video('dk11_grounded.mp4', '밑판 없는 팔레트 장면. 지게차가 팔레트 양 옆면을 차례로 본 뒤 정면으로 돌아와 포크를 넣고 들어 옮김', T('S11_CAP1'), 'shot rc14a')}
{video('dk11_shelf.mp4', '선반이 놓인 장면. 지게차가 여러 관측 지점에서 선반을 보지만 접근하지 않고 멈춤', T('S11_CAP2'), 'shot rc14b')}
<div class="stack rc14r">{table(cells('S11_TH'), rows('S11', 3), 'comparison h7 bd14')}
{lgd(('line', C_APPROACH, '접근 경로'), ('line', C_TRANSPORT, '운반 경로'), ('line', C_RETURN, '복귀 경로'), ('ring', C_DROP, '하역 위치'))}</div>
</div>
{band('S11_BAND')}
""",
    """밑판 없는 팔레트와 선반의 구별입니다. 현장에는 다리 아홉 개짜리 겹쳐 쌓는 플라스틱 팔레트처럼 밑판이 없는 팔레트도 있어서 이것도 집는 대상으로 정했습니다. 문제는 입구 쪽 앞면만 보면 선반도 밑판 없는 팔레트와 비슷하게 보인다는 점입니다. 그래서 멀리서 인식한 뒤 팔레트 양 옆면으로 가서 옆면을 찍고, 양쪽 모두 블록 줄이 보이면 팔레트로 인정합니다. 밑판은 있어도 되고 없어도 됩니다. 옆면이 깊이 방향으로 막혀 있으면 선반으로 보고 거부합니다. 일반 팔레트와 밑판 없는 팔레트는 모두 옆면을 확인한 뒤 집어 옮겼고, 선반은 멀리서부터 받침 구조를 확인하지 못해 팔레트로 받아들이지 않았고 포크를 넣으려 하지 않았습니다. 옆면을 보러 가는 만큼 한 사이클이 약 50퍼센트 길어지는데, 지금은 자율 동작을 먼저 확보하고 속도는 나중에 줄일 계획입니다. (전환)""",
    [(BDS, '결론 표: S+ line_2_m_side · random_1_m_side 각 3/3 두 면 present → 완주, S+g grounded 3/3 두 면 absent → 허가 → 완주, S− shelf_closed 3/3 원거리 support_unverified · 삽입 전환 없음; 완주 사이클 +73.2–86.5 s(약 +50 %)'),
     (f'{ROBOT} docs/decisions/0004 D6 (2026-10-27 개정)', '밑판 없는 팔레트는 집는 대상, 음성은 선반 · 받침대 등'),
     (RENDER, 'dk_grounded_random_1_s0(grounded, quarter · chase · robot-camera) · dk_shelf_random_2_s0(shelf_closed, quarter)')],
    '영상: Isaac Sim (이번 렌더)', '소프트웨어')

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
<div class="stack sy14r">{table(cells('S13_TH'), rows('S13', 5), 'comparison h7 syt14')}</div>
</div>
{band('S13_BAND')}
""",
    """여기서부터 하드웨어입니다. 시뮬레이션에서 만든 소프트웨어를 실제 차량에 올리는 구성입니다. 전원은 12볼트 배터리 하나이고, 메인보드 전원부가 모터용 12볼트, 보드와 센서용 5볼트, Jetson용 19볼트를 만듭니다. 상위 제어는 Jetson Orin Nano Super로, 팔레트 인식과 위치 추정, 경로 계획과 추종을 맡고 시뮬레이션에서 쓴 소프트웨어를 그대로 올립니다. 하위 제어는 자체 설계한 메인보드의 STM32H743으로, 바퀴 속도와 조향, 승강 위치를 제어하고 명령이 끊기면 정지합니다. 모터는 뒤 바퀴 좌우와 조향, 승강의 네 개이고, DRV8244 드라이버 네 개와 엔코더 네 개가 붙습니다. 센서는 과제의 Gemini 335Le와 같은 스테레오 깊이 방식인 D435i와 2D LiDAR A2M12입니다. (전환)""",
    [(W11, '09 장 전력 · 제어 계통(12 V · 5 V · 19 V, Jetson ↔ STM32H743 USB, DRV8244 × 4, 엔코더 MT6701 × 2 · KTH7801 × 2)'),
     ('사진', 'hw_jetson.jpg NVIDIA 제품 페이지 이미지(© NVIDIA), h02_board_top.jpg EasyEDA 3D 렌더(9주차), hw_d435.jpg Wikimedia Commons Marc Auledas CC BY-SA 4.0, hw_lidar.jpg 과제 브리프 3쪽 — SOURCES.md'),
     ('docs/hardware.md', 'D435i 선정 이유(같은 스테레오 방식 · 팀 사용 경험 · ROS 2 자료)')],
    '그림: 제품 사진과 메인보드 설계 렌더', '하드웨어')

# ----------------------------------------------------------------- main board
add(T('S14_NAME'), T('S14_NAME'), 55, f"""
<h2 class="headline">{T('S14_HEAD')}</h2>
<div class="mb14 grow">
{img('h02_board_top.jpg', '메인보드 V1.0 3D 렌더 윗면. 위쪽에 코어 보드 헤더, 아래쪽에 모터 단자', T('S14_CAP1'), 'shot mb14a')}
{img('h03_layout_top.jpg', '메인보드 PCB 배치도 앞면. 외곽 치수선 114.173 × 91.567 mm', T('S14_CAP2'), 'shot mb14b')}
<div class="stack mb14r">{table(cells('S14_TH'), rows('S14', 4), 'comparison h7 mbt14')}</div>
</div>
{band('S14_BAND')}
""",
    """메인보드입니다. 기존 장난감 지게차의 제어기는 릴레이로 모터를 켜고 끄기만 해서 속도나 위치를 정밀하게 제어할 수 없었고, 그래서 하위 제어 보드를 직접 설계했습니다. 메인보드 V1.0은 114.2 곱하기 91.6밀리미터로, STM32H743 코어 보드를 얹고 모터 드라이버 네 개와 세 가지 전압의 전원부를 담았습니다. 엔코더 보드와, 절대 엔코더 신호를 차동 신호로 바꿔 메인보드까지 보내는 변환 보드도 함께 설계했습니다. 11월 24일에 납땜과 조립을 마치고 펌웨어를 처음 올렸고, 30초 연속 통신에서 빠진 메시지가 없고 명령 왕복 시간은 가장 길어도 9.14밀리초였습니다. 비상정지는 보드 밖에서 콘솔과 통신 끊김 정지로 처리하고, 이 V1.0을 실차까지 그대로 씁니다. (전환)""",
    [(ARRIVE, '2 절 S0: fw-normal 굽기 · 검증 통과, 링크 30 s seq_gaps 0 · frame_errors 0 · rtt 최대 9.14 ms(mcu 주기 10 ms)'),
     (W11, '10 장 보드 4종(메인보드 114.2 × 91.6, MT6701 · KTH7801 엔코더 보드, STDS 변환 보드)'),
     (LEAD, 'PCB V1.0 이 최종판, 비상정지는 PCB 밖 소프트웨어(사용자 2026-11-18)'),
     ('그림', 'h02_board_top.jpg · h03_layout_top.jpg (9주차, EasyEDA 렌더 · 배치도) — SOURCES.md')],
    '그림: 메인보드 V1.0 설계 렌더와 PCB 배치도', '하드웨어')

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
    """실제 장비 연결입니다. 11월 17일에 하위 제어 보드와 노트북, Jetson을 각각 10분씩 연결했을 때 통신 누락이 없었고 명령 왕복 시간은 가장 길어도 약 10밀리초였습니다. Jetson은 최대 성능 모드에서 여섯 코어에 5분 동안 최대 부하를 걸어도, 20밀리초마다 보내야 하는 명령 간격이 가장 길 때 29.6밀리초로 기준 80밀리초 안이었습니다. D435i는 Jetson에 연결해 관성 센서를 2분 동안 기록했고 자이로 400헤르츠, 가속도 200헤르츠로 빠짐없이 들어왔습니다. 이 관성 센서는 SLAM의 방향 보정에 쓰려는 것입니다. LiDAR는 아직 연결 시험 전입니다. (전환)""",
    [(HWDAY, 'H743 링크: 노트북 · Jetson 각 600 s, seq 틈 0, 왕복 최대 10.15 · 10.26 ms; 다리 정체 MAXN_SUPER 부하 최대 29.6 ms(기준 80 ms 미만); D435i IMU 120.2 s 자이로 399.8 Hz · 가속도 200.1 Hz · dropped 0; A2M12 미실시'),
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
</div>
{band('S17_BAND')}
""",
    """3D 프린트 부품입니다. 왼쪽은 Jetson과 메인보드를 한 거치대에 겹쳐 얹고 80밀리미터 팬을 단 조립입니다. 메인보드에 나사 구멍이 없어 걸쇠로 끼우는 거치대와 받침 트레이를 만들었고, 1차 출력물로 맞춰 본 뒤 고쳤습니다. 가운데는 RS-550 모터 뒤에 엔코더 보드를 고정하는 마운트로, 모터 캔에 끼워 엔코더 칩을 축 중심에 맞춥니다. 절대 엔코더용과 자기 엔코더용 두 가지가 있습니다. 오른쪽은 조향축 끝에 자석을 고정하는 캡으로, 축 지름 10밀리미터에 맞는 구멍 지름을 고르려고 세 가지 지름의 시험품을 뽑았습니다. (전환)""",
    [(f'{ROBOT} artifacts/cad/driver-fan-mount/jetson_stack/ (git 무시, 로컬)', 'README: 개정 3 = 1차 출력 피드백, 받침 트레이 추가; render_assembly_iso_fan_side.png 의 제목 줄을 잘라냄'),
     (f'{ROBOT} artifacts/cad/rs550-encoder-mount/', 'README 개정 6(2026-12-02, KTH 세트 출력 뒤); render_kth_assembly.png 왼쪽 그림만, 제목 줄 잘라냄'),
     (f'{ROBOT} artifacts/cad/steer-shaft-magnet-cap/', '맞춤 시험품 구멍 10.20 / 10.35 / 10.50 mm; render_cap_fit_plate.png 오른쪽 그림만, 영문 설명 잘라냄')],
    '그림: CAD 렌더 (영문 주석을 잘라냄)', '하드웨어')

# ----------------------------------------------------------------- schedule
add(T('S18_NAME'), T('S18_NAME'), 45, f"""
<h2 class="headline">{T('S18_HEAD')}</h2>
{table(cells('S18_TH'), rows('S18', 3), 'comparison h7 sch14')}
{band('S18_BAND')}
""",
    """남은 일정입니다. 10월 중순부터 11월까지 시뮬레이션에서는 시연 시나리오와 연속 이송, 인식과 위치 추정, 콘솔 기능을 진행했고, 하드웨어는 메인보드 설계부터 제작, 펌웨어, Jetson과 카메라 연결까지 마쳤습니다. 12월 초인 지금은 모터 벤치 시험을 마무리하고 엔코더와 거치대를 달면서, 시뮬레이션 소프트웨어를 실차 입력에 연결하고 있습니다. 12월 중에 바닥 주행, LiDAR로 실차 위치 추정을 거쳐 실차 운반 임무까지 하는 것이 목표입니다. (전환)""",
    [(LEAD, '남은 순서: 바닥 주행 → 실차 위치 추정 → 실차 운반 임무(12월 중, 사용자 2026-12-03)'),
     (ARRIVE, '메인보드 제작 2026-11-24'), (BENCH, '벤치 2026-11-30')],
    '표: 시기별 진행과 계획', '결론')

# ----------------------------------------------------------------- questions
add(T('S19_NAME'), T('S19_NAME'), 60, f"""
<h2 class="headline">{T('S19_HEAD')}</h2>
{table(cells('S19_TH'), rows('S19', 5), 'comparison h7 qa14')}
{band('S19_BAND')}
""",
    """마지막으로 여쭙고 싶은 것이 다섯 가지 있습니다. 첫째, 실제 차량으로 시연할 시나리오를 어느 것으로 하면 좋을지입니다. 실차는 일자 배치처럼 단순한 장면부터 시작하려고 합니다. 둘째, 하역 위치 보정에 쓰는 LiDAR 높이의 표지를 실제 현장 하역 칸에 둘 수 있는지입니다. 셋째, 개발 차량의 포크가 0.32미터까지만 올라가서, 시연용 컨베이어 높이를 낮출 수 있는지 아니면 컨베이어 시나리오를 빼도 되는지입니다. 넷째, 현장 영상과 3D 포인트 클라우드 자료, 그리고 제안해 주셨던 Gemini 335 카메라 대여가 가능한지입니다. 다섯째, 과제 이후에도 이어서 협력할 방향을 함께 논의할 수 있는지입니다. 이상으로 발표를 마치겠습니다. 질문 있으시면 해 주시기 바랍니다.""",
    [(W08, '시연 시나리오 메일(2026-10-19)의 Gemini 335 대여 제안 · 컨베이어 높이'),
     (f'{ROBOT} PR #99', '하역 칸 LiDAR 높이 표지 — 실차 현장 설치는 리보틱스 확인 사항')],
    '표: 리보틱스에 확인할 사항', '질의응답')


TITLE = '리보틱스 2차 미팅'


def build():
    total = sum(s['seconds'] for s in slides)
    sections = []
    script = [f'# {TITLE} · 발표 원고', '',
              f'{len(slides)}장 · 시간 배분 합계 {total//60}분 {total%60}초(팀원이 12장 뒤에 넣는 군집 제어 장 제외). 쪽별 배정 시간은 발표 연습 후 조정한다.', '',
              '기준일: 2026-12-03. 2–12쪽은 Isaac 시뮬레이션 결과, 13–17쪽은 실제 장비 · 설계 렌더다. 원고는 발표자 문체(합니다체)로 썼고, (전환)은 다음 쪽으로 넘기는 자리다.', '']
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
