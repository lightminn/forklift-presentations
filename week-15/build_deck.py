"""Build the week 15 UOS web deck and its Korean speaker script.

Run from any directory with Python 3. No third-party build dependencies.

Week 15 (2026-12-09, a normal class deck after week 14; the Riibotics meeting moved to week 16): the main board and
the Jetson went onto the chassis (2026-12-01/02 photos) and the truck was teleoperated on the floor for the first time
(2026-12-08 night). Order: what happened to the week 14 plan -> assembly photos -> the first teleoperated drive (phone
video beside the console -> Jetson/board -> chassis chain, team photos) -> what the first drive set (steering zero and
range figure, wheel direction, start current, Wi-Fi) -> the console with LiDAR, camera and per-part status (screen
recording) -> raised surfaces in Isaac Sim (chase-view render) -> plan. No bottom bands. Screen text is agy's (Gemini 4
Neon High); the narration is written directly (script-md-no-agy). Team faces are cropped out of every photo and clip.
"""
from html import escape
from pathlib import Path
import json
import re
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
slides = []

ROBOT = 'lightminn/forklift main'
LOCAL = 'forklift docs/references/team-hardware/2026-12-09/ (로컬 전용, 공개 저장소에 올리지 않음)'
STEER = f'{ROBOT} docs/validation/2026-12-08-steering-zero-range.md'
LEAD = '총괄 세션 기록 (2026-12-08 밤 – 12-09)'
BENCH = 'forklift docs/references/team-hardware/2026-11-24-motor-bench/ · 2026-11-27-steer-hold/ (로컬 전용, 공개 저장소에 올리지 않음)'
A2B2 = f'{ROBOT} docs/validation/2026-12-04-lift-height-a2b2-isaac.md'
SPARSE = f'{ROBOT} docs/validation/2026-12-05-conveyor-sparse-scan-gate.md'
GPU = f'{ROBOT} docs/validation/2026-12-09-gpu-ransac-count.md'
RENDER = 'ws1 /home/projects/forklift/test_runs/la2a_smoke_83387ee6/conveyor_raised/run/view_chase.mp4 (정답 위치 실행, 성공)'

# Screen text of slides 01-07, written by agy (Gemini 4 Neon High, 2026-12-09) from per-slide raw material for an
# audience that does not know the development history. Sent back once on facts: S02_L1 (the print date is not known),
# S04 figure labels (left is +, right is -), S04_ROW2 (the wheel angle was by eye). Facts checked against the sources.
# 2026-12-09 later: the console's parts capture showed internal part codes, so S05_P* is a plain table (agy); the user
# asked for more hardware, so H02-H04 (main board, encoder parts, chassis wiring) were added and S01 renumbered (agy);
# sent back once on H03_CAP1 (the collar is on the motor's rear shaft) and H04_CAP3 (new wiring is not confirmed).
# H03 rewritten by agy after the user confirmed all three printed parts are fitted (renders captioned as design renders).
# H05 (bench slide) and the renumbered S01 page column by agy after the user sent the 11-24 / 11-27 bench material.
# Later the same day the user asked for the encoder-parts slide back (restored without the week-7 line), said both wheel
# encoders read fine now (S05_P4, S07 by agy), and asked for the raised-surface clip unbroken. Earlier: drop everything earlier decks already said, and the chassis wiring slide. Main board + bench merged
# (H02, agy; render, specs and bench results were in weeks 9/11/14), S03_D* by agy carry the wiring slide's new facts,
# S07 goal row dropped (week 14). Earlier: S01 / S04 / S06 / S07 table rows cut to one or two lines per cell by agy (user: slide 1 too wordy, 2026-12-09); dropped detail is in the narration.
TXT = {"S01_TITLE": "14주차 이후 진행", "S01_HEADLINE": "자체 메인보드, 엔코더, Jetson을 차체에 달고 12월 8일 첫 주행", "S01_HEAD": "14주차 계획 | 지금 상태 | 쪽", "S01_ROW1": "바닥 주행<br>모터 장착 뒤 직진·조향 측정 | 차체 장착, 12월 8일 첫 주행<br>조향 측정 완료, 직진 쏠림만 남음 | 02–05", "S01_ROW2": "지도 작성<br>LiDAR로 실제 공간 지도 만듦 | LiDAR와 카메라 콘솔에 표시<br>엔코더 이용한 지도 작성은 아직 | 06", "S01_ROW3": "포크 승강<br>실물 시험 후 높이에 맞춰 제어 | 실차 포크 높이 센서 미연결<br>시뮬 0.13 m 집고 놓기 확인 | 07", "S01_ROW4": "운반 임무<br>실제 차량으로 수행 | 남은 센서와 조향 보정 뒤 진행 | 08", "S03_TITLE": "원격조종 첫 주행", "S03_HEADLINE": "Wi-Fi 조종으로 실내 바닥에서 실차의 앞뒤 주행과 좌우 회전을 확인", "S03_CAP_VIDEO": "실내 홀 바닥에서 원격조종 첫 주행", "S03_N1": "운용 콘솔", "S03_N2": "Jetson과 메인보드", "S03_N3": "지게차 차체", "S03_D1": "", "S03_D2": "3D 출력 거치대로 묶고 기존 모터 배선을 연결", "S03_D3": "LiDAR·카메라·엔코더 장착, 포크는 미연결", "S04_TITLE": "첫 주행에서 맞춘 값", "S04_HEADLINE": "조향 ±30.3°와 전류 10 A, 명령 유지 1.0 s로 주행 문제 해결", "S04_FIG_TITLE": "실측한 조향 센서 범위", "S04_FIG_LEFT": "왼쪽 끝 +30.3°", "S04_FIG_RIGHT": "오른쪽 끝 −30.3°", "S04_FIG_ZERO": "가운데 영점 0°", "S04_HEAD": "항목 | 처음 주행 | 바꾼 뒤", "S04_ROW1": "바퀴 방향 | 같은 전진 명령에<br>두 뒷바퀴가 반대로 돎 | 오른쪽 바퀴 회전 방향을<br>뒤집어 함께 앞으로 주행", "S04_ROW2": "조향 영점과<br>좌우 범위 | 조향 각도 센서의 가운데와<br>좌우 끝 값을 모르는 상태 | 차를 들어 좌우 끝 측정<br>가운데 영점, 센서 ±30.3°", "S04_ROW3": "출발 전류 | 끝까지 꺾고 출발 시 5.6 A<br>메인보드 5 A 보호로 정지 | 보호 한도를 구속 전류 수준인<br>10 A로 올려 정상 출발", "S04_ROW4": "Wi-Fi 지연 | 0.2 s 남짓 통신이 끊기면<br>0.3 s 명령이 만료돼 정지 | Wi-Fi 절전 끄고 명령 유지<br>1.0 s로 늘려 끊김 없이 조종", "S05_TITLE": "콘솔 센서와 부품 상태", "S05_HEADLINE": "운용 콘솔에서 LiDAR와 카메라를 보며 없는 부품 기능만 꺼서 주행", "S05_CAP_VIDEO": "LiDAR 지도, D435i 컬러와 깊이", "S05_CAP_PARTS": "콘솔 부품 상태 (개별 끄기 가능)", "S05_L1": "부품이 없거나 고장 나도 해당 기능만 끄고 나머지 주행은 계속 가능", "S06_TITLE": "높은 받침 시뮬레이션", "S06_HEADLINE": "작업 높이에 맞춰 0.13 m 받침 집고 놓기를 시뮬레이션에서 완주", "S06_CAP_VIDEO": "0.13 m 받침 집고 놓기 (정답 위치)", "S06_LEG1": "접근 경로", "S06_LEG2": "운반 경로", "S06_LEG3": "복귀 경로", "S06_LEG4": "놓을 자리", "S06_HEAD": "작업 | 결과", "S06_ROW1": "받침에서 다른 받침으로<br>컨베이어 높이 0.13 m | LiDAR SLAM 추정으로 완주<br>놓은 자리 오차 13–28 mm", "S06_ROW2": "바닥에서 선반 칸으로<br>선반 높이 0.13 m | LiDAR SLAM 추정으로 완주<br>놓은 자리 오차 6–9 mm", "S06_ROW3": "실차 프로그램 적용<br>받침에서 바닥으로 | 모의 차량 가상 보드 시험 완료<br>실차는 포크 높이 센서 연결 뒤", "S07_TITLE": "남은 과제와 다음 계획", "S07_HEADLINE": "공간 지도를 만들고 조향 유격 보정과 포크 연결 뒤 실차 운반", "S07_HEAD": "구분 | 지금 → 다음 단계", "S07_ROW1": "지도 작성 | 두 바퀴 센서 모두 정상, 미작성<br>→ 직접 몰며 센서·LiDAR로 작성", "S07_ROW2": "조향 | 조향 기구의 유격(헐거움)이 큼<br>→ 유격 보정·자이로 영점 재확인", "S07_ROW3": "포크 승강 | 포크 높이 센서 미연결<br>→ 연결 뒤 실차 집고 놓기 시험", "S07_ROW4": "팔레트 인식 속도 | GPU로 옮겨 PC 시간 약 절반<br>→ Jetson 측정 뒤 적용 결정", "S05_PHEAD": "부품 | 콘솔에 나온 상태", "S05_P1": "조향 각도 센서 | 정상", "S05_P2": "포크 높이 센서 | 없음 → 포크 조작만 꺼짐", "S05_P3": "왼쪽 바퀴 회전 센서 | 정상", "S05_P4": "오른쪽 바퀴 회전 센서 | 정상", "S05_P5": "LiDAR | 정상", "H02_TITLE": "메인보드 실물과 벤치 구동", "H02_HEADLINE": "메인보드와 Jetson 거치대 실물 조립, 벤치 구동 영상", "H02_CAP1": "납땜한 메인보드, 방열판과 모터 커넥터", "H02_CAP3": "시험용 모터 전압을 올렸다 내리며 구동", "H02_CAP4": "조향 각도를 유지한 채 손으로 기어 비틈", "H03_TITLE": "엔코더 장착 부품", "H03_HEADLINE": "자석으로 각도를 읽는 엔코더 고정 부품을 모두 3D 출력해 실차에 장착", "H03_CAP1": "바퀴 모터 3 mm 뒤축에 끼운 자석 칼라", "H03_CAP2": "바퀴 엔코더 고정 마운트 (설계 렌더)", "H03_CAP3": "조향 축 끝 자석 캡 (설계 렌더)", "H03_CAP4": "조향 엔코더 고정 타워 (설계 렌더)"}


def T(k):
    # keep a number and its unit on one line (U+00A0, also safe inside escaped attributes)
    t = re.sub(r'(\d) (mm|cm|m|A|V|s|rad/s|rev/s|%)(?![A-Za-z])', '\\1\u00a0\\2', TXT[k])
    # and a numeric range (5–30) on one line: word joiners around the en dash
    return re.sub(r'(\d)–(\d)', '\\1\u2060–\u2060\\2', t)


def cells(k):
    return tuple(c.strip() for c in T(k).split(' | '))


def add(label, title, seconds, body, notes, sources, foot):
    slides.append(dict(label=label, title=title, seconds=seconds, body=body,
                       notes=notes, sources=sources, foot=foot))


def img(src, alt, cap=None, cls='shot'):
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return (f'<figure class="{cls}"><img class="media" src="assets/{src}" '
            f'alt="{escape(alt, quote=True)}">{c}</figure>')


def vid(src, poster, aria, cap=None, cls='shot'):
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return (f'<figure class="{cls}"><video class="media" src="assets/{src}" poster="assets/{poster}" '
            f'autoplay loop muted playsinline aria-label="{escape(aria, quote=True)}"></video>{c}</figure>')


def lgd(*items):
    """Legend: (kind, colour, text), kind line / ring / box."""
    out = []
    for kind, colour, text in items:
        if kind == 'ring':
            sw = f'<span class="sw ring" style="border-color:{colour}"></span>'
        elif kind == 'box':
            sw = f'<span class="sw" style="background:{colour}"></span>'
        else:
            sw = f'<span class="sw ln" style="background:{colour}"></span>'
        out.append(f'<span class="lg">{sw}{text}</span>')
    return f'<div class="lgd7">{"".join(out)}</div>'


def table(head, rows, cls='comparison h7'):
    h = ''.join(f'<th>{x}</th>' for x in head)
    body = ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><tr>{h}</tr>{body}</table>'


C_BLUE, C_LIGHT, C_DARK = '#2f74c0', '#d6e4f5', '#1b1f24'
# path overlay colours of the Isaac renders (src/forklift_core/mission/core.py show_path, as in weeks 12 and 14)
C_APPROACH, C_TRANSPORT, C_RETURN, C_DROP = '#0d73ff', '#ffa60a', '#8c33d9', '#22e022'


def svg(cls, w, h, aria, parts):
    return (f'<svg class="diagram {cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(aria, quote=True)}">'
            f'<g font-family="var(--uos-font)">{"".join(parts)}</g></svg>')


def steer_fig():
    """Steering sensor range, top view: the two measured ends 690 counts apart = +/-30.3 deg, zero at their middle."""
    import math
    W, H, cx, cy, R = 520, 360, 260, 330, 270
    half = 30.3
    pt = lambda deg, r: (cx + r * math.sin(math.radians(deg)), cy - r * math.cos(math.radians(deg)))
    lx, ly = pt(-half, R)
    rx, ry = pt(half, R)
    p = [f'<path d="M{cx},{cy} L{lx:.1f},{ly:.1f} A{R},{R} 0 0 1 {rx:.1f},{ry:.1f} Z" fill="{C_LIGHT}"/>']
    for x, y in ((lx, ly), (rx, ry)):
        p.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{C_BLUE}" stroke-width="5" stroke-linecap="round"/>')
    zx, zy = pt(0, R + 20)
    p.append(f'<line x1="{cx}" y1="{cy}" x2="{zx:.1f}" y2="{zy:.1f}" stroke="{C_DARK}" stroke-width="3" stroke-dasharray="10 7"/>')
    p.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{C_DARK}"/>')
    p.append(f'<text x="{zx:.1f}" y="{zy - 12:.1f}" text-anchor="middle" font-size="22" font-weight="700" fill="{C_DARK}">{T("S04_FIG_ZERO")}</text>')
    p.append(f'<text x="{lx - 6:.1f}" y="{ly - 14:.1f}" text-anchor="middle" font-size="22" font-weight="700" fill="{C_BLUE}">{T("S04_FIG_LEFT")}</text>')
    p.append(f'<text x="{rx + 6:.1f}" y="{ry - 14:.1f}" text-anchor="middle" font-size="22" font-weight="700" fill="{C_BLUE}">{T("S04_FIG_RIGHT")}</text>')
    aria = ('조향 센서 범위를 위에서 본 부채꼴. 가운데 점선이 영점, 좌우 파란 선이 실측 끝으로 각각 30.3도, '
            '그 사이 연한 파랑 영역이 조향 범위')
    return svg('str15', W, H, aria, p)


# ----------------------------------------------------------------- cover
add('개발 진행 보고', '15주차\n자율 지게차 개발', 15, '',
    """안녕하십니까. 15주차 자율 지게차 개발 진행 상황을 발표할 김광민이라고 합니다. 이번에는 메인보드와 차량용 컴퓨터를 실제 차체에 달고, 처음으로 차를 바닥에서 원격조종해 본 결과를 중심으로 말씀드리겠습니다. (전환)""",
    [], '진행 보고')

# ----------------------------------------------------------------- 1 progress
add(T('S01_TITLE'), '01  ' + T('S01_TITLE'), 35, f"""
<h2 class="headline">{T('S01_HEADLINE')}</h2>
{table(cells('S01_HEAD'), [cells(f'S01_ROW{i}') for i in (1, 2, 3, 4)], 'comparison h7 st14 st15')}
""",
    """14주차에 말씀드린 계획이 지금 어떻게 됐는지부터 보겠습니다. 바닥 주행은 메인보드와 엔코더, Jetson을 차체에 달고 12월 8일 밤 처음으로 바닥에서 원격조종했습니다. 조향은 가운데와 좌우 끝을 재서 측정을 마쳤고, 남은 것은 줄자로 직진 쏠림을 재는 일입니다. 지도 작성은 LiDAR와 카메라를 연결해 콘솔에 띄우는 데까지 했고, 바퀴 엔코더 값을 함께 쓰는 실제 공간 지도는 아직 만들지 않았습니다. 포크 승강은 실차 센서를 아직 연결하지 않았고, 시뮬레이션에서 높은 받침에서 집고 놓는 기능을 확인했습니다. 실제 차량 운반 임무는 아직입니다. 이번 발표는 하드웨어 작업을 먼저 보여 드리고, 소프트웨어는 뒤에 짧게 말씀드리겠습니다. (전환)""",
    [('presentation week-14/build_deck.py 07 장', '14주차 다음 계획 표(바닥 주행 · 포크 승강 · 지도 작성 · 12 월 중 실차 운반 목표)'),
     (LOCAL, '12-01 · 12-02 조립 사진, 12-09 01:46 원격조종 영상, 12-09 콘솔 화면 녹화'),
     (LEAD, '12-08 밤 첫 바닥 원격조종; 조향 영점 · 범위는 차를 들어 측정, 직진 쏠림 측정 전; LiDAR · 카메라 연결; 승강 센서 미연결'),
     ('엔코더', '두 바퀴 엔코더 값은 지금 모두 정상, 엔코더를 쓰는 실제 지도 작성은 아직(사용자 확인, 2026-12-09)'),
     (A2B2, '높이 0.13 m 받침 집기 · 놓기 Isaac 실행')],
    '표: 14주차에 적은 계획과 지금 상태')

# ----------------------------------------------------------------- 2 main board and bench (week 14 reported both in words)
add(T('H02_TITLE'), '02  ' + T('H02_TITLE'), 55, f"""
<h2 class="headline">{T('H02_HEADLINE')}</h2>
<div class="ph15 b3 grow">
{img('h03_board_side.jpg', '책상 위의 실제 메인보드를 옆에서 본 사진. 파란 방열판을 붙인 드라이버 칩 넷과 노란 커넥터 넷, 위에 겹친 Jetson, 왼쪽에 검은 80 mm 팬', T('H02_CAP1'))}
{vid('h05_drive.mp4', 'h05_drive.jpg', '손에 든 작은 검은 시험용 모터가 돌고, 뒤의 전원 장치 전류 표시가 1 A 안팎에서 오르내리는 영상', T('H02_CAP3'))}
{vid('h05_hold.mp4', 'h05_hold.jpg', '피니언 기어가 달린 조향 모터를 손에 들고 손가락으로 기어를 비틀어 보는 영상', T('H02_CAP4'))}
</div>
""",
    """14주차에 말로 보고드린 메인보드와 벤치 시험을 이번에는 실물 사진과 영상으로 보여 드리겠습니다. 왼쪽은 납땜해 조립한 메인보드를 옆에서 본 모습입니다. 파란 방열판을 붙인 모터 드라이버 칩 네 개와 노란 모터 커넥터 네 개가 보이고, 위에 Jetson을 겹치고 옆에 팬을 달았습니다. 가운데 영상은 11월 24일 책상에서 작은 시험용 모터를 메인보드로 돌린 것으로, 모터 전압 비율을 5퍼센트에서 30퍼센트까지 올렸다 내렸습니다. 오른쪽 영상은 11월 27일, 조향 모터 축에 각도 센서를 달고 메인보드가 모터를 지금 자리에 붙잡아 둔 상태에서 손으로 기어를 비틀어 본 것입니다. 이 확인을 마친 뒤 모터를 차체에 달았습니다. (전환)""",
    [(LOCAL + ' photos/', '20261201_215956.jpg(보드 옆면) — EXIF 촬영 시각'),
     (BENCH, '20261124_185642.mp4(18:56:42–18:57:18), 20261127_040509.mp4(04:05:10–04:05:43) — 영상 시각은 creation_time; 파일별 md5 는 각 폴더 README'),
     (f'{ROBOT} docs/validation/2026-11-24-arrival-day.md', 'L 삼각파 구동(진단 이미지): 듀티 0.05 → 0.30 → 0.05, 주기 10 s × 3, 시험용 모터(실 모터 기준선 아님)'),
     (f'{ROBOT} docs/validation/2026-11-27-bench-fw-bench-m-hold.md', 'M(조향) 모터 축에 KTH7801 시험 장착; 영상 = hold30_here_1127_040508(현재 자리 유지, 손으로 비틀기)'),
     ('이전 발표와 겹침', '보드 3D 렌더 · 크기 · 전원 구성(9 · 11 주차), 11-24 조립과 벤치 첫 구동 · 위치 유지 결과(14 주차)는 화면 · 원고에서 뺌(사용자 2026-12-09)')],
    '사진 · 영상: 2026-11-24 · 11-27 · 12-01 팀 촬영')

# ----------------------------------------------------------------- 3 encoder parts (restored at the user's request; incremental/absolute line was week 7)
add(T('H03_TITLE'), '03  ' + T('H03_TITLE'), 40, f"""
<h2 class="headline">{T('H03_HEADLINE')}</h2>
<div class="ph15 q4 grow">
{img('e_collar.jpg', '손에 든 바퀴 모터의 뒷면. 가운데 축에 회색 3D 프린트 고리가 끼워져 있고 노란선과 초록선이 단자에 연결됨', T('H03_CAP1'))}
{img('e_mt.png', '모터 뒤에 끼운 노랑과 주황 3D 프린트 마운트가 초록 엔코더 기판을 축 위에 잡는 설계 그림', T('H03_CAP2'))}
{img('e_cap.png', '구멍 지름이 조금씩 다른 주황 원통 캡 네 개를 출력판에 놓은 설계 그림', T('H03_CAP3'))}
{img('e_tower.png', '조향 축을 둘러싸는 주황 원통 타워 설계 그림, 위에 엔코더 기판을 놓는 자리', T('H03_CAP4'))}
</div>
""",
    """다음은 엔코더를 다는 부품입니다. 기판과 자석을 축에 맞춰 붙이는 부품은 저희가 설계해 3D 프린터로 출력했고, 모두 실차에 달아 첫 주행에 썼습니다. 맨 왼쪽은 바퀴 모터의 지름 3밀리미터 뒤축에 끼운 자석 칼라 사진입니다. 나머지 셋은 단 부품의 실물 사진이 없어 설계 렌더로 보여 드립니다. 바퀴 모터 뒤에 엔코더 기판을 자석 위 일정한 간격으로 잡는 마운트, 조향 축 끝에 자석을 축 중심에 잡는 캡, 조향 엔코더 기판을 그 자석 위에 세우는 타워입니다. 지금은 조향과 두 바퀴 엔코더 값이 모두 제대로 들어옵니다. (전환)""",
    [(f'{ROBOT} docs/references/team-hardware/2026-10-26-adapter-print/20261026_145743.jpg (로컬 전용)', '모터 뒤축(3 mm)에 끼운 자석 칼라 = 9 주차 h05_mounted.jpg'),
     (f'{ROBOT} artifacts/cad/rs550-encoder-mount/render_mt_assembly.png', '바퀴(MT6701) 엔코더 마운트 조립 그림(revision 6b), 왼쪽 그림만 자름'),
     (f'{ROBOT} artifacts/cad/steer-shaft-magnet-cap/render_cap_fit_plate.png', '조향 축 자석 캡 맞춤 출력판(14 주차 h17_cap.png 와 같은 자름)'),
     (f'{ROBOT} artifacts/cad/steer-encoder-tower/render_tower_views.png', '조향(KTH7801) 엔코더 타워, 첫 그림만 자름; README 의 2026-12-04 「not printed yet, not fitted yet」 은 그 뒤 출력 · 장착으로 바뀜(아래 장착 상태)'),
     ('장착 상태', '사용자 답(총괄 전달, 2026-12-09): 바퀴 L · R 엔코더 마운트, 조향 축 자석 캡, 조향 엔코더 타워 모두 출력 · 실차 장착, 12-08 첫 주행에 씀. 실물 사진이 없어 그림 2–4 는 설계 렌더이고 캡션에 「설계 렌더」로 밝힘. 두 바퀴 엔코더 값은 지금 모두 정상(사용자 확인, 2026-12-09)')],
    '사진: 2026-10-26 팀 촬영, 그림: 설계 렌더(실차에 장착한 부품)')

# ----------------------------------------------------------------- 3 first teleop drive
def node(src, alt, k):
    return (f'<div class="nd15">{img(src, alt, None, "shot")}'
            f'<div class="ndt15"><h3>{T("S03_N" + k)}</h3>' + (f'<p>{T("S03_D" + k)}</p>' if TXT.get("S03_D" + k) else '') + '</div></div>')


add(T('S03_TITLE'), '04  ' + T('S03_TITLE'), 50, f"""
<h2 class="headline">{T('S03_HEADLINE')}</h2>
<div class="dr15 grow">
{vid('s03_drive.mp4', 's03_drive_poster.jpg', '넓은 실내 홀의 회색 바닥에서 빨간 장난감 지게차가 원격조종으로 앞뒤로 달리고 좌우로 꺾으며 도는 영상', T('S03_CAP_VIDEO'), 'shot drv15')}
<div class="ch15">
{node('s03_console.jpg', '노트북 브라우저의 운용 콘솔 화면. 가운데 장애물 지도, 오른쪽 수동 조종 패널', '1')}
<div class="ar15" aria-hidden="true"></div>
{node('s03_stack.jpg', 'Jetson과 메인보드를 겹친 묶음과 팬 거치대', '2')}
<div class="ar15" aria-hidden="true"></div>
{node('s03_truck.jpg', '바닥 위의 빨간 지게차 차체를 뒤에서 본 모습', '3')}
</div>
</div>
""",
    """12월 8일 밤, 처음으로 차를 바닥에 내려 원격조종했습니다. 왼쪽 영상은 넓은 실내 홀에서 차를 앞뒤로 몰고 좌우로 꺾어 돌린 모습입니다. 오른쪽은 이날 쓴 구성입니다. 원래 차의 배선을 정리해 모터 전선을 메인보드로 옮겼고, Jetson과 메인보드는 3D 출력 거치대로 묶어 차에 실었습니다. LiDAR와 D435i 카메라도 차에 달아 Jetson에 연결했습니다. 이날은 두 뒷바퀴와 조향 모터만 돌렸고, 포크 모터와 높이 센서는 아직 연결하지 않았습니다. (전환)""",
    [(LOCAL + ' videos/20261209_0146_teleop_drive.mp4', '폰 촬영 74.3 s 중 13–49 s 를 1.5 배속(24 s), 1280 × 720, 소리 없음; 앞뒤로 사람 얼굴이 보이는 구간은 뺌'),
     (LOCAL + ' screencasts/Screencast_20261209_012443.mp4', '콘솔 그림: 20 s 프레임을 줄임'),
     (LEAD, '12-08 밤 첫 주행 구성: 메인보드 · Jetson 탑재, 바퀴 L · R · 조향 모터 연결, RPLIDAR A2M12 · D435i 를 Jetson 에 연결, 승강 모터 · 센서 미연결'),
     ('장착 상태', '사용자 답(총괄 전달, 2026-12-09): 바퀴 L · R 엔코더 마운트, 조향 축 자석 캡, 조향 엔코더 타워 모두 출력 · 실차 장착, 12-08 첫 주행에 씀'),
     ('지운 장', '차체 배선 사진 장(12-01 차체 밑 · 계기판 사진)은 사용자 질문(2026-12-09)으로 빼고, 남길 사실만 이 장 설명 줄로 옮김; 연결 구조(브라우저 → Wi-Fi → Jetson → USB → 메인보드)는 8 · 11 주차와 겹쳐 뺌')],
    '영상 · 사진: 2026-12-09 실차 원격조종, 팀 촬영')

# ----------------------------------------------------------------- 4 values set on the first drive
add(T('S04_TITLE'), '05  ' + T('S04_TITLE'), 55, f"""
<h2 class="headline">{T('S04_HEADLINE')}</h2>
<div class="vl15 grow">
<div class="stack sf15"><p class="panel-h">{T('S04_FIG_TITLE')}</p>{steer_fig()}</div>
{table(cells('S04_HEAD'), [cells(f'S04_ROW{i}') for i in (1, 2, 3, 4)], 'comparison h7 vt15')}
</div>
""",
    """첫 주행에서 맞춘 값은 네 가지입니다. 먼저 바퀴 방향입니다. 같은 전진 명령에 두 뒷바퀴가 서로 반대로 돌아서, 오른쪽 바퀴의 회전 방향 설정을 뒤집었습니다. 다음은 조향입니다. 조향 각도 센서의 가운데 값을 몰랐기 때문에 차를 들어 앞바퀴를 띄우고, 조향 모터로 좌우 끝까지 두 번씩 꺾어 센서 값을 읽었습니다. 왼쪽 그림처럼 두 끝은 센서 기준으로 좌우 30.3도였고, 그 한가운데를 영점으로 정했습니다. 앞바퀴는 눈으로 보기에 20도에서 30도쯤 꺾였습니다. 세 번째는 출발 전류입니다. 조향을 끝까지 꺾은 채 출발하면 바퀴 모터에 5.6암페어가 흘러 메인보드의 5암페어 과전류 보호가 차를 세웠습니다. 그래서 한도를 모터가 멈춰 있을 때 흐르는 전류 수준인 10암페어로 올렸고, 모터 드라이버 칩의 보호는 그대로 둡니다. 마지막은 Wi-Fi입니다. 조종 입력이 0.2초쯤 끊기면 0.3초만 유효한 명령이 만료돼 차가 멈췄습니다. Jetson의 Wi-Fi 절전을 끄고 명령 유효 시간을 1초로 늘린 뒤로는 끊기지 않고 조종했습니다. (전환)""",
    [(STEER, '차를 들어 듀티 ±0.3 으로 각 끝 두 번: 왼쪽 cum +300 · 원시 187, 오른쪽 cum −390 · 원시 3593, D = 690 카운트(4,096 = 360°) → 반범위 345 카운트 = 30.32°, 가운데 원시 3938 = 영점, 앞바퀴 눈대중 20–30°'),
     (LEAD, '바퀴 방향: 같은 명령에 L · R 반대 → wheel_duty_sign (+1, −1); 출발 전류: 오른쪽 끝까지 꺾고 출발 시 L 5.6 A 로 보드 과전류(5 A) 래치 → 10 A(모터 구속 수치, 사용자 결정), DRV8244 내부 보호 유지; Wi-Fi: 브라우저 입력 약 0.2 s 끊김 → 명령 유효 0.3 s 만료 → MCU 명령 시간 초과 정지 → Jetson Wi-Fi 절전 끔 · command_max_age 0.3 → 1.0 s(사용자 결정)'),
     ('그림', '센서 기준 실측 끝 ±30.3°와 영점을 그린 부채꼴(바퀴 각도가 아님, 센서는 기어 유격 앞 축)')],
    '그림 · 표: 2026-12-08 실차 측정과 설정')

# ----------------------------------------------------------------- 5 console with LiDAR and camera
add(T('S05_TITLE'), '06  ' + T('S05_TITLE'), 40, f"""
<h2 class="headline">{T('S05_HEADLINE')}</h2>
<div class="cn15 grow">
{vid('s05_console.mp4', 's05_console_poster.jpg', '운용 콘솔 화면 녹화. 가운데 어두운 바탕에 LiDAR가 본 물체 주변을 파란 칸으로 칠한 장애물 지도와 빨간 LiDAR 점, 지게차를 나타내는 화살표 상자. 왼쪽 아래 전방 카메라 영상, 오른쪽 아래 깊이 영상', T('S05_CAP_VIDEO'), 'shot cnv15')}
<div class="stack cnr15">
<p class="panel-h">{T('S05_CAP_PARTS')}</p>
{table(cells('S05_PHEAD'), [cells(f'S05_P{i}') for i in (1, 2, 3, 4, 5)], 'comparison h7 pt15')}
<p class="ln15">{T('S05_L1')}</p>
</div>
</div>
""",
    """다음은 운용 콘솔입니다. 이번에는 시뮬레이션이 아니라 차에 단 실제 LiDAR와 D435i 카메라의 값이 콘솔에 들어왔습니다. 오른쪽 표는 이날 콘솔에 나온 부품 상태입니다. 원격조종할 때는 부품 하나가 없거나 고장 나도 차 전체를 멈추지 않고, 그 부품에 기대는 기능만 끕니다. 이날은 포크 높이 센서를 연결하지 않아 포크 조작만 꺼진 채로 바퀴와 조향을 조종했습니다. (전환)""",
    [(LOCAL + ' screencasts/Screencast_20261209_012443.mp4', '83.1 s 전체를 2 배속, 지도 · 카메라 · 깊이 영역만 자름(2880 × 1800 에서 (340, 260) 부터 1950 × 1540 → 1152 px); 브라우저 전체화면이라 주소창 · 탭 · 계정 없음'),
     ('부품 표', '같은 녹화 20 s 프레임의 부품 상태 칸을 평이한 말로 옮긴 표(캡처에는 내부 부품 코드가 보여 쓰지 않음): 조향 KTH 정상, 승강 KTH 없음 → 포크 꺼짐, MT L 정상, MT R 미관측 → 속도 미측정, 라이다 정상'),
     (f'{ROBOT} PR #760 · #764 (원격조종 부품별 기능 축소, 경고 후 진행)', '부품이 없거나 무효면 그 기능만 끄고 운전, 부품별 끄기 버튼; 멈추는 것은 STOP · 링크 · 과전류 · 조종권 상실'),
     (LEAD, '12-09 D435i · RPLIDAR A2M12 연결, 콘솔 재시작'),
     ('바퀴 엔코더', '녹화 당시(12-09 01:24) 콘솔은 오른쪽 바퀴 엔코더를 미관측으로 보였으나 그 뒤 두 바퀴 모두 정상으로 읽힘(사용자 확인, 2026-12-09); 표는 지금 상태')],
    '영상: 2026-12-09 실차 콘솔 화면 녹화')

# ----------------------------------------------------------------- 6 raised surfaces (Isaac)
add(T('S06_TITLE'), '07  ' + T('S06_TITLE'), 35, f"""
<h2 class="headline">{T('S06_HEADLINE')}</h2>
<div class="rs15 grow">
<div class="stack rsv15">
{vid('s06_raised.mp4', 's06_raised_poster.jpg', 'Isaac Sim 렌더. 지게차 뒤를 따라가는 시점에서 초록 받침 위의 팔레트를 포크를 올려 집고, 운반해 다른 초록 받침 위에 내려놓는 장면. 파랑 접근 경로, 주황 운반 경로, 보라 복귀 경로, 초록 고리 놓을 자리', T('S06_CAP_VIDEO'), 'shot rsm15')}
{lgd(('line', C_APPROACH, T('S06_LEG1')), ('line', C_TRANSPORT, T('S06_LEG2')), ('line', C_RETURN, T('S06_LEG3')), ('ring', C_DROP, T('S06_LEG4')))}
</div>
{table(cells('S06_HEAD'), [cells(f'S06_ROW{i}') for i in (1, 2, 3)], 'comparison h7 rt15')}
</div>
""",
    """실제 작업장에서는 팔레트가 바닥이 아니라 컨베이어나 선반 위에 있기도 합니다. 그래서 작업마다 집는 면과 놓는 면의 높이를 받아, 그 높이에 맞춰 포크를 올리고 내리는 기능을 시뮬레이션에서 만들었습니다. 왼쪽 영상은 Isaac Sim에서 높이 0.13미터 받침 위의 팔레트를 집어 다른 받침에 내려놓는 장면이고, 이 영상의 실행은 시뮬레이터가 알려 준 정답 위치로 돌았습니다. 오른쪽 표는 LiDAR SLAM으로 위치를 추정하며 돌린 결과입니다. 받침에서 집어 받침에 놓는 작업은 운반과 하역, 복귀까지 세 번 모두 끝까지 마쳤고, 놓은 자리 오차는 13에서 28밀리미터였습니다. 바닥에서 집어 선반 칸에 놓는 작업도 세 번 모두 마쳤고 오차는 6에서 9밀리미터였습니다. 받침에서 집어 바닥에 놓는 흐름은 실차용 프로그램에도 넣어, 실제 보드 대신 모의 차량으로 시험했습니다. 실차 시험은 포크 높이 센서를 연결한 뒤에 하겠습니다. (전환)""",
    [(SPARSE, 'conveyor_raised(집기 · 놓기 모두 0.13 m 받침) MODE=slam s0–s2 성공, 배달 오차 17.3 / 27.6 / 13.1 mm (잡 24728, 스냅숏 sg_144bac80, 성긴 스캔 게이트 150)'),
     (A2B2, 'aisle_rack_level(바닥에서 집어 0.13 m 선반 칸에 놓기) MODE=slam s0–s2 성공, 배달 오차 6.8 / 8.5 / 6.4 mm (잡 24342); 받침 높이 0.13 m 는 Isaac 처짐에 맞춘 시험 장면 값'),
     (f'{ROBOT} docs/plans/2026-12-08-real-raised-surface-17a.md (커밋 263656015 · ecd7fef62 · 48caa960e · d5fc62c74)', '실차 경로의 받침 집기 → 바닥 놓기, HIL conveyor-to-floor 시험'),
     (RENDER, 'sha256 7384de7a267dd584…, MODE=truth(정답 위치) seed 0 성공, 스냅숏 83387ee6; 8–112 s(접근 · 집기 · 운반 · 놓기)를 끊지 않고 4 배속 26 s · 1280 × 720')],
    '영상: Isaac Sim 렌더(정답 위치 실행), 표: Isaac Sim LiDAR SLAM 실행')

# ----------------------------------------------------------------- 7 plan
add(T('S07_TITLE'), '08  ' + T('S07_TITLE'), 35, f"""
<h2 class="headline">{T('S07_HEADLINE')}</h2>
{table(cells('S07_HEAD'), [cells(f'S07_ROW{i}') for i in (1, 2, 3, 4)], 'comparison h7 pl14 pl15')}
""",
    """다음 계획입니다. 먼저 지도입니다. 두 바퀴 엔코더 값이 모두 제대로 읽히는 것을 확인했으니, 차를 직접 몰면서 엔코더와 LiDAR로 실제 공간의 지도를 만들겠습니다. 조향은 기구의 유격이 커서, 유격 폭을 재 제어에 보정을 넣고, D435i 카메라 안의 자이로로 똑바로 가는 조향 영점을 다시 확인하겠습니다. 포크 높이 센서를 연결해 받침 높이에 맞춰 집고 놓는 것을 실차로 시험하겠습니다. 소프트웨어 쪽에서는 팔레트 인식 계산의 일부를 GPU로 옮겼습니다. 연구실 PC에서는 결과가 그대로이고 시간은 절반 정도였고, 차량용 컴퓨터 Jetson에서 재 본 뒤 기본으로 켤지 정하겠습니다. 이것들을 마친 뒤 실제 차량으로 운반 임무를 시험하겠습니다. 이상으로 발표를 마치겠습니다. 질문 있으시면 해 주시기 바랍니다.""",
    [('엔코더', '두 바퀴 엔코더 모두 정상으로 읽힘(사용자 확인, 2026-12-09); 엔코더 · LiDAR 로 실제 지도 작성은 다음 단계'),
     (LEAD, '12-09: 조향 유격 측정 · 보상 계획(승인), D435i yaw 로 영점 · 곡률 표'),
     (GPU, 'ws1 RTX 5070 Ti · Jetson 판 venv(잡 26453): 읽기 50 개 결과 동일, 개수 벡터 1,329 동일, 읽기 시간 비 0.51–0.58(다른 잡과 겹침); 채택은 Jetson 측정 뒤'),
     ('이전 발표와 겹침', '「12 월 중 실제 차량으로 운반 임무」 목표 행은 14 주차 07 장과 같아 뺌(사용자 2026-12-09)')],
    '표: 다음 계획')


TITLE = '15주차 자율 지게차 개발'
TOTAL = 360


def build():
    assert len(slides) == 9, len(slides)
    assert sum(s['seconds'] for s in slides) == TOTAL, sum(s['seconds'] for s in slides)
    sections = []
    script = [f'# {TITLE} · 발표 원고', '',
              f'{len(slides)}장 · 시간 배분 합계 {TOTAL//60}분 {TOTAL%60}초. 쪽별 배정 시간은 발표 연습 후 조정한다.', '',
              '기준일: 2026-12-09. 2–5쪽은 실제 차량(2026-12-01 · 12-02 조립, 12-08 밤 첫 원격조종), 6쪽은 Isaac 시뮬레이션 결과다(SOURCES.md). '
              '원고는 발표자 문체(합니다체)로 썼고, (전환)은 다음 쪽으로 넘기는 자리다.', '']
    elapsed = 0
    for i, s in enumerate(slides, 1):
        source_lines = '\n'.join(f'{label}: {url}' for url, label in s['sources'])
        notes = (f"권장 {s['seconds']}초\n\n{s['notes']}\n\n"
                 f"[Sources]\n{s['foot']}\n{source_lines}\n[/Sources]")
        if i == 1:
            component = (f'<x-import component-from-global-scope="UOSSlideDS.TitleSlide" '
                         f'hint-size="100%,100%" title="{escape(s["title"], quote=True)}" '
                         f'subtitle="팔레트 핸들링 경로 생성 및 제어"></x-import>'
                         f'<img class="partner-mark" src="assets/riibotics-logo.png" '
                         f'alt="Riibotics">')
        else:
            component = (f'<x-import component-from-global-scope="UOSSlideDS.ContentSlide" '
                         f'hint-size="100%,100%" title="{escape(s["title"], quote=True)}">'
                         f'<div class="slide-body">{s["body"]}</div></x-import>')
        section_class = ' class="title-section"' if i == 1 else ''
        sections.append(
            f'<section{section_class} '
            f'data-label="{escape(s["label"], quote=True)}" data-screen-label="{i:02d}" '
            f'data-duration="{s["seconds"]}" data-speaker-notes="{escape(notes, quote=True)}" '
            f'style="background:#fff">\n{component}\n</section>')
        end = elapsed + s['seconds']
        script += [f'## {i}쪽 · {s["label"]} ({elapsed//60:02d}:{elapsed%60:02d}–{end//60:02d}:{end%60:02d}, {s["seconds"]}초)',
                   '', s['notes'], '']   # no [Sources] blocks in the script (user, 2026-10-14); SOURCES.md and the speaker notes keep them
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
        json.dumps([{k: v for k, v in s.items() if k != 'body'} for s in slides],
                   ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Built {len(slides)} slides; timing {elapsed}s; '
          f'Korean script {sum(len(s["notes"]) for s in slides)} characters.')


if __name__ == '__main__':
    build()
