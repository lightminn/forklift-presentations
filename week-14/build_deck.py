"""Build the week 14 UOS web deck and its Korean speaker script.

Run from any directory with Python 3. No third-party build dependencies.

Week 14 (2026-12-03, a normal class deck after week 12; there was no week 13): the main board V1.0 drove real motors
off the chassis for the first time. Order: what happened to the week 12 plan -> the board and the bench screen ->
steering-motor coast and hold / wheel-motor grip -> the measured wheel-motor speed and the raised encoder limit ->
three 3D-printed mounts (design renders; no real photos, lead decision) -> SLAM localization with boxes the map does
not have (Isaac render of the box scene, job 23692) -> plan. No bottom bands (none of the candidate bands stated a fact
found nowhere else). Screen text is agy's (Gemini 4 Neon High); the narration is written directly (script-md-no-agy).
"""
from html import escape
from pathlib import Path
import json
import re
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
slides = []

ROBOT = 'lightminn/forklift main'
ARRIVAL = f'{ROBOT} docs/validation/2026-11-24-arrival-day.md'
BENCH = f'{ROBOT} docs/validation/2026-11-30-bench-console-real-board.md'
BENCH_C = f'{ROBOT} docs/validation/2026-11-28-bench-console-c-browser.md'
JUMP = f'{ROBOT} docs/validation/2026-12-02-encoder-jump-limit-bench.md'
SLAMACC = f'{ROBOT} docs/validation/2026-11-30-slam-loc-accuracy.md'
SLAMRAW = f'{ROBOT} docs/validation/2026-11-30-slam-loc-accuracy/results/compact.json'
CAD = f'{ROBOT} artifacts/cad/'
R14 = 'ws1 /home/projects/forklift/test_runs/deck14w/ (isaac_array 23692, 스냅숏 d14w_fa0c9795 = main fa0c9795)'

# Screen text of slides 01-07, written by agy (Gemini 4 Neon High, 2026-12-03) from per-slide raw material for an
# audience that does not know the development history. Sent back twice on facts: S03 headline (the hold test was a
# separate test, the 4 A limit was not shown to prevent overheating), S06 headline/note (the SLAM-vs-odometry contrast
# was week 6; the new fact is the unmapped boxes), S05 mount name (wheel and steering/lift versions), S04 note 1 (the
# old limit is not shown to be the cause), S03 row 1 (the coast and the hold were two separate tests). Facts checked against the validation documents named in the sources.
TXT = {'S06_LEG_APPROACH': '접근 경로', 'S06_LEG_TRANSPORT': '운반 경로', 'S06_LEG_RETURN': '복귀 경로', 'S06_LEG_DROP': '하역 위치', 'S06_LEG_BOX': '지도에 없는 상자', "S01_TITLE": "12주차 이후 진행", "S01_HEADLINE": "메인보드 조립 후 모터를 처음 돌렸고 차량 측정과 LiDAR는 다음 단계", "S01_HEAD": "12주차 계획 | 지금 상태 | 쪽", "S01_ROW1": "메인보드로 모터와<br>엔코더 실제 구동 | 11월 24일 보드 조립 후<br>차체 밖에서 바퀴·조향 모터 구동 | 02–04", "S01_ROW2": "실제 차량 직진과<br>조향·재출발 측정 | 미진행, 모터를 차체에 단 뒤<br>바닥 주행과 함께 측정 예정 | 07", "S01_ROW3": "LiDAR를 노트북과<br>Jetson에 연결 | 연결 전, 수동 주행으로<br>스캔을 기록하는 도구 준비 | 07", "S01_ROW4": "계획 외 추가 작업 | 3D 프린트 고정 부품 설계·제작<br>SLAM 위치 추정 정확도 시험 | 05–06", "S02_TITLE": "메인보드로 모터 구동", "S02_HEADLINE": "직접 설계한 메인보드를 조립해 벤치 화면으로 바퀴와 조향 모터 첫 구동", "S02_CAP_BOARD": "메인보드 V1.0 3D 설계 렌더", "S02_CAP_SCREEN": "브라우저 벤치 화면 (모의 차량 연결 예시)", "S02_L1": "차체에서 뗀 바퀴 모터와 조향 모터에 엔코더를 붙여 메인보드에 연결", "S02_L2": "Jetson이 USB로 펌웨어를 굽고 노트북 브라우저로 벤치 화면에 접속", "S02_L3": "모터 축과 구동 방식, 세기, 시간을 골라 돌리고 매 실행을 기록", "S03_TITLE": "모터 위치 제어 시험", "S03_HEADLINE": "출력만 끊으면 약 0.35 바퀴 더 돌고, 위치 유지는 4 A 제한에서 버티고 복귀", "S03_CHART_TITLE": "조향 모터 반 바퀴 이동 (한 바퀴 4,096)", "S03_MARK_TARGET": "목표 2,048", "S03_MARK_CUT": "출력 차단 2,055", "S03_MARK_END": "멈춤 (+약 1,450)", "S03_HEAD": "대상 | 시험 방법 | 결과", "S03_ROW1": "조향 모터<br>절대 엔코더 | 반 바퀴 돌린 뒤 출력을 끊음<br>위치 유지는 따로 시험<br>(목표 자리로 되밀어 지킴) | 끊은 뒤 약 0.35 바퀴 더 돎<br>위치 유지 10초 동안 끝 오차 0", "S03_ROW2": "바퀴 모터<br>바퀴 엔코더 | 4 A 전류 제한 상태에서<br>위치 유지 중 손으로<br>모터 축을 꽉 잡음 | 과열·고장 없이 12.9초 버팀<br>손을 놓자 목표 자리로<br>그대로 복귀", "S04_TITLE": "바퀴 모터 속도와 한도", "S04_HEADLINE": "최고 199.9 rev/s를 실측해 엔코더 허용 한도를 271 rev/s로 상향", "S04_CHART_TITLE": "모터축 초당 회전수 (rev/s)", "S04_BAR1": "듀티 0.49 실측", "S04_BAR2": "12 V 듀티 1.0 무부하", "S04_BAR3": "배터리 만충 13 V 환산", "S04_BAR4": "새 한도 (여유 1.25배)", "S04_OLD": "이전 추정 한도 153", "S04_NOTE1": "듀티 0.74부터 엔코더 값이 멈췄고 속도는 튄 값을 버리는 이전 한도 부근", "S04_NOTE2": "새 한도 바퀴 21.3 rad/s를 양쪽에 적용했고 주행 상한 8 rad/s는 유지", "S05_TITLE": "3D 프린트 부품", "S05_HEADLINE": "보드와 모터, 엔코더를 고정할 3D 프린트 부품 3종 설계 렌더", "S05_N1": "Jetson·메인보드 거치대", "S05_N2": "RS-550 모터 엔코더 마운트", "S05_N3": "조향축 자석 고정 캡", "S05_D1": "나사 구멍 없는 메인보드를 걸쇠로 고정하고 80 mm 팬 장착", "S05_D2": "옆에서 끼우고 통풍 구멍 키로 회전 방지, 바퀴용과 조향·승강용 2종", "S05_D3": "10 mm 조향축 끝에 끼우며 구멍 지름 3종을 출력해 선정", "S06_TITLE": "SLAM 위치 정확도", "S06_HEADLINE": "지도를 만든 뒤 상자를 새로 놓아도 SLAM 위치 추정이 흔들리지 않음", "S06_CHART_TITLE": "주행 중 최대 위치 오차 (cm)", "S06_SCENE1": "팔레트 일자 배치", "S06_SCENE2": "팔레트 무작위 배치", "S06_LEG1": "SLAM (상자 없음)", "S06_LEG2": "SLAM (지도에 없는 상자)", "S06_LEG3": "바퀴 회전만 계산", "S06_INTRO": "Isaac Sim에서 미리 만든 지도로 약 113 m를 주행하며 지도에 없는 상자를 놓고 실제 위치와 비교", "S06_NOTE": "대부분 시간의 오차 변화는 −0.8 ~ +0.3 cm로 두 장면 모두 1 cm 안", "S07_TITLE": "다음 계획", "S07_HEADLINE": "바닥 주행과 포크 승강, LiDAR 지도를 붙여 12월 중 실제 차량으로 운반", "S07_HEAD": "구분 | 지금 → 다음", "S07_ROW1": "바닥 주행 | 바퀴 속도 제어를 구현해 벤치에서 시험 중<br>→ 모터를 차체에 달고 바닥 직진과 조향을 센서와 줄자로 측정", "S07_ROW2": "포크 승강 | 바닥 감지로 원점을 잡는 기능을 벤치 화면에 구현 (실물 시험 전)<br>→ 실물 시험 후 집고 놓는 높이에 맞춘 포크 제어 적용", "S07_ROW3": "지도 작성 | 콘솔 수동 주행으로 LiDAR 스캔과 바퀴 기록을 남기는 도구 준비<br>→ LiDAR 연결 후 실제 공간 지도와 출발 자리를 만들어 위치 추정", "S07_ROW4": "방향 보정 | D435i 자이로로 방향 추정을 보정하는 방법을 시뮬레이션에서 비교 중 (결과 전)", "S07_ROW5": "목표 | 12월 중 실제 차량으로 운반 임무"}


def T(k):
    # keep a number and its unit on one line (U+00A0, also safe inside escaped attributes)
    return re.sub(r'(\d) (mm|cm|m|A|V|rad/s|rev/s)(?![A-Za-z])', '\\1\u00a0\\2', TXT[k])


def cells(k):
    return tuple(c.strip() for c in TXT[k].split(' | '))


def add(label, title, seconds, body, notes, sources, foot):
    slides.append(dict(label=label, title=title, seconds=seconds, body=body,
                       notes=notes, sources=sources, foot=foot))


def img(src, alt, cap=None, cls='shot'):
    c = f'<figcaption>{cap}</figcaption>' if cap else ''
    return (f'<figure class="{cls}"><img class="media" src="assets/{src}" '
            f'alt="{escape(alt, quote=True)}">{c}</figure>')


def lgd(*items):
    """Legend: (kind, colour, text), kind line / ring / dash / dot."""
    out = []
    for kind, colour, text in items:
        if kind == 'ring':
            sw = f'<span class="sw ring" style="border-color:{colour}"></span>'
        elif kind == 'dash':
            sw = f'<span class="sw dash" style="border-color:{colour}"></span>'
        elif kind == 'box':
            sw = f'<span class="sw" style="background:{colour}"></span>'
        elif kind == 'dot':
            sw = f'<span class="sw dt" style="background:{colour}"></span>'
        else:
            sw = f'<span class="sw ln" style="background:{colour}"></span>'
        out.append(f'<span class="lg">{sw}{text}</span>')
    return f'<div class="lgd7">{"".join(out)}</div>'


def table(head, rows, cls='comparison h7'):
    h = ''.join(f'<th>{x}</th>' for x in head)
    body = ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows)
    return f'<table class="{cls}"><tr>{h}</tr>{body}</table>'


C_BLUE, C_LIGHT, C_ORANGE, C_RED, C_GREY = '#2f74c0', '#8fb3dc', '#d9822b', '#d64541', '#9aa3ad'
# overlay colours of the Isaac renders (src/forklift_core/mission/core.py show_path, as in week 12) and the box colour sampled from the render
C_APPROACH, C_TRANSPORT, C_RETURN, C_DROP, C_BOX = '#0d73ff', '#ffa60a', '#8c33d9', '#22e022', '#d8cbb0'


def svg(cls, w, h, aria, parts):
    return (f'<svg class="diagram {cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(aria, quote=True)}">'
            f'<g font-family="var(--uos-font)">{"".join(parts)}</g></svg>')


def coast_chart():
    """Steering motor, absolute encoder 4,096 counts per turn: commanded half turn, power cut at 2,055, stop near 3,505."""
    W, H, x0, x1, y, bh = 1160, 150, 40, 1120, 58, 30
    sx = lambda c: x0 + (x1 - x0) * c / 4096
    cut, end = 2055, 2055 + 1450
    p = [f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{bh}" rx="4" fill="#e6eaef"/>',
         f'<rect x="{x0}" y="{y}" width="{sx(cut) - x0:.1f}" height="{bh}" rx="4" fill="{C_BLUE}"/>',
         f'<rect x="{sx(cut):.1f}" y="{y}" width="{sx(end) - sx(cut):.1f}" height="{bh}" fill="{C_ORANGE}"/>',
         f'<line x1="{sx(2048):.1f}" y1="{y - 14}" x2="{sx(2048):.1f}" y2="{y + bh + 14}" stroke="#1b1f24" stroke-width="3"/>',
         f'<text x="{sx(2048):.1f}" y="{y - 22}" text-anchor="middle" font-size="21" font-weight="700" fill="#1b1f24">{T("S03_MARK_TARGET")}</text>',
         f'<text x="{sx(cut):.1f}" y="{y + bh + 38}" text-anchor="middle" font-size="21" font-weight="700" fill="{C_BLUE}">{T("S03_MARK_CUT")}</text>',
         f'<line x1="{sx(end):.1f}" y1="{y - 14}" x2="{sx(end):.1f}" y2="{y + bh + 4}" stroke="{C_ORANGE}" stroke-width="3"/>',
         f'<text x="{sx(end):.1f}" y="{y - 22}" text-anchor="middle" font-size="21" font-weight="700" fill="{C_ORANGE}">{T("S03_MARK_END")}</text>',
         f'<text x="{x0}" y="{y + bh + 38}" text-anchor="start" font-size="18" fill="#3c4650">0</text>',
         f'<text x="{x1}" y="{y + bh + 38}" text-anchor="end" font-size="18" fill="#3c4650">4,096</text>']
    aria = ('조향 모터 엔코더 눈금 0부터 4,096까지의 막대. 0에서 2,055까지 파랑, 목표 2,048에 검은 세로선, '
            '2,055에서 출력을 끊은 뒤 약 3,505까지 주황으로 더 돈 구간')
    return svg('cst14', W, H, aria, p)


SPEEDS = ((T('S04_BAR1'), 93, C_BLUE, '93'), (T('S04_BAR2'), 199.9, C_BLUE, '199.9'),
          (T('S04_BAR3'), 216.6, C_LIGHT, '216.6'), (T('S04_BAR4'), 271, C_ORANGE, '271'))


def speed_chart():
    """Wheel motor shaft speed, rev/s (12-02 bench, motor L alone, no load); dashed: the old jump limit 153."""
    W, H, lx, bx, top, row, bh = 780, 300, 250, 262, 44, 62, 36
    s = 440 / 300
    p = []
    for i, (name, v, col, lab) in enumerate(SPEEDS):
        yy = top + i * row
        p.append(f'<text x="{lx}" y="{yy + bh / 2 + 7}" text-anchor="end" font-size="19" fill="#1b1f24">{name}</text>'
                 f'<rect x="{bx}" y="{yy}" width="{v * s:.1f}" height="{bh}" rx="3" fill="{col}"/>'
                 f'<text x="{bx + v * s + 8:.1f}" y="{yy + bh / 2 + 7}" font-size="20" font-weight="700" fill="#1b1f24">{lab}</text>')
    xo = bx + 153 * s
    p.append(f'<line x1="{xo:.1f}" y1="{top - 12}" x2="{xo:.1f}" y2="{top + 4 * row - 14}" stroke="{C_RED}" stroke-width="3" stroke-dasharray="8 6"/>'
             f'<text x="{xo:.1f}" y="{top - 20}" text-anchor="middle" font-size="19" font-weight="700" fill="{C_RED}">{T("S04_OLD")}</text>'
             f'<line x1="{bx}" y1="{top - 8}" x2="{bx}" y2="{top + 4 * row - 18}" stroke="#8c97a3" stroke-width="2"/>')
    aria = ('모터축 초당 회전수 가로 막대. ' + ', '.join(f'{n} {l}' for n, _, _, l in SPEEDS)
            + '. 이전 추정 한도 153에 빨간 점선')
    return svg('spd14', W, H, aria, p)


SLAM_MAX = ((T('S06_SCENE1'), 7.1, 6.2, 62), (T('S06_SCENE2'), 5.0, 4.8, 82))   # cm: SLAM no boxes, SLAM boxes, odometry
SLAM_COL = (C_BLUE, C_ORANGE, C_GREY)


def slam_chart():
    """Max position error per scene over four sessions each (Isaac, 2026-11-30); odometry from the no-box sessions."""
    W, H, base, bw, gap = 560, 270, 220, 62, 10
    s = 170 / 90
    p = [f'<line x1="20" y1="{base}" x2="{W - 10}" y2="{base}" stroke="#8c97a3" stroke-width="2"/>']
    for g, (name, *vals) in enumerate(SLAM_MAX):
        x0 = 50 + g * 270
        for i, v in enumerate(vals):
            x, h = x0 + i * (bw + gap), v * s
            lab = f'{v:.1f}' if i < 2 else f'{v:g}'
            p.append(f'<rect x="{x}" y="{base - h:.1f}" width="{bw}" height="{h:.1f}" rx="3" fill="{SLAM_COL[i]}"/>'
                     f'<text x="{x + bw / 2}" y="{base - h - 8:.1f}" text-anchor="middle" font-size="20" font-weight="700" fill="#1b1f24">{lab}</text>')
        p.append(f'<text x="{x0 + 1.5 * bw + gap}" y="{base + 30}" text-anchor="middle" font-size="19" font-weight="700" fill="#1b1f24">{name}</text>')
    aria = ('주행 중 최대 위치 오차 막대그래프, 단위 cm. ' + '. '.join(
        f'{n}: SLAM 상자 없음 {a:g}, 지도에 없는 상자 {b:g}, 바퀴 회전만 계산 {c:g}' for n, a, b, c in SLAM_MAX))
    return svg('slm14', W, H, aria, p)


def slam_legend():
    return lgd(('box', SLAM_COL[0], T('S06_LEG1')), ('box', SLAM_COL[1], T('S06_LEG2')), ('box', SLAM_COL[2], T('S06_LEG3')))


VIDEO = (ROOT / 'assets' / 's06_boxes.mp4').exists()

# ----------------------------------------------------------------- cover
add('개발 진행 보고', '14주차\n자율 지게차 개발', 15, '',
    """안녕하십니까. 14주차 자율 지게차 개발 진행 상황을 발표할 김광민이라고 합니다. 이번에는 직접 설계한 메인보드로 모터를 처음 돌려 본 결과와, 지도에 없는 물체가 생겼을 때 SLAM 위치 추정이 얼마나 정확한지 시험한 결과를 말씀드리겠습니다. (전환)""",
    [], '진행 보고')

# ----------------------------------------------------------------- 1 progress
add(T('S01_TITLE'), '01  ' + T('S01_TITLE'), 40, f"""
<h2 class="headline">{T('S01_HEADLINE')}</h2>
{table(cells('S01_HEAD'), [cells(f'S01_ROW{i}') for i in (1, 2, 3, 4)], 'comparison h7 st14')}
""",
    """12주차 발표에서 다음 할 일로 세 가지를 말씀드렸습니다. 첫째, 메인보드로 모터와 엔코더를 실제로 돌리는 일은 11월 24일 보드를 조립한 뒤 차체에서 뗀 모터로 진행했고, 2쪽부터 4쪽에서 말씀드리겠습니다. 둘째, 실제 차량으로 직진과 조향, 재출발을 재는 일은 모터를 아직 차체에 달지 않아 하지 못했습니다. 셋째, LiDAR도 아직 연결하지 못했고, 대신 직접 몰면서 스캔을 기록하는 도구를 준비했습니다. 계획에 없던 일로는 보드와 엔코더를 고정할 3D 프린트 부품을 설계했고, SLAM 위치 정확도 시험을 했습니다. (전환)""",
    [(f'presentation week-12/build_deck.py 08 장', '12주차 다음 주 계획 세 줄(실차 측정 · LiDAR 연결 · 모터 구동)'),
     (ARRIVAL, '메인보드 V1.0 납땜이 늦어 11-24 에 조립 · 첫 굽기'),
     (f'{ROBOT} docs/plans/2026-12-03-real-survey-map.md', '수동 주행 스캔 · 바퀴 기록 도구(실제 지도 준비), LiDAR 미연결')],
    '표: 12주차에 적은 계획과 지금 상태')

# ----------------------------------------------------------------- 2 board and bench screen
add(T('S02_TITLE'), '02  ' + T('S02_TITLE'), 55, f"""
<h2 class="headline">{T('S02_HEADLINE')}</h2>
<div class="bd14 grow">
{img('h02_board_top.jpg', '메인보드 V1.0 윗면 3D 렌더. 파란 기판 위쪽에 하위 제어 보드를 꽂는 두 줄 핀 소켓, 아래 가장자리에 모터 단자, 오른쪽에 노란 전원 단자와 큰 코일', T('S02_CAP_BOARD'), 'shot bdf14')}
<div class="stack bdr14">
{img('s02_bench.png', '브라우저 벤치 화면. 왼쪽에 모터 축과 구동 방식, 세기, 시간을 고르는 칸, 오른쪽에 실행 기록 목록', T('S02_CAP_SCREEN'), 'shot bdf14 scr14')}
<ol class="steps14"><li>{T('S02_L1')}</li><li>{T('S02_L2')}</li><li>{T('S02_L3')}</li></ol>
</div>
</div>
""",
    """먼저 메인보드입니다. 왼쪽은 팀이 직접 설계한 메인보드의 3D 렌더입니다. 하위 제어 보드 STM32H743을 꽂고 바퀴, 조향, 포크 승강 모터를 이 보드에서 돌립니다. 11월 24일에 부품을 납땜해 조립하고 펌웨어를 처음 올렸습니다. 모터는 아직 차체에 달지 않았기 때문에, 차체에서 뗀 바퀴 모터와 조향 모터 뒤에 엔코더를 붙여 책상 위에서 돌렸습니다. 오른쪽은 이때 쓰는 벤치 화면입니다. 메인보드에 연결된 Jetson이 USB로 펌웨어를 굽고, 노트북 브라우저로 Jetson의 벤치 화면에 접속합니다. 어느 모터를 어떤 방식으로, 얼마나 세게, 몇 초 돌릴지 고르면 돌아가고, 실행할 때마다 기록이 남습니다. 화면은 실제 보드 대신 모의 차량에 연결해 찍은 예시입니다. (전환)""",
    [(ARRIVAL, '11-24 V1.0 조립(납땜) · 첫 굽기(S0) · 링크 확인'),
     (f'{ROBOT} docs/plans/2026-11-27-bench-console.md', '벤치 콘솔: Jetson 이 USB 로 굽기, 노트북 브라우저 접속, 축 · 방식 · 세기 · 시간 선택, 실행마다 기록'),
     (BENCH, '11-30 실제 보드 벤치 콘솔 세션'),
     ('그림', 'h02_board_top.jpg 는 week-09 의 EasyEDA 3D 렌더(설계 렌더, 실물 사진 아님 — 총괄 결정 2026-12-03 실물 사진 받지 않음); s02_bench.png 는 ' + BENCH_C + ' 의 모의 차량 캡처 after_bench_driving.png 를 잘라 씀 — SOURCES.md')],
    '그림: 메인보드 3D 설계 렌더, 벤치 화면(모의 차량 연결 예시)')

# ----------------------------------------------------------------- 3 position control
add(T('S03_TITLE'), '03  ' + T('S03_TITLE'), 60, f"""
<h2 class="headline">{T('S03_HEADLINE')}</h2>
<div class="stack cs14"><p class="panel-h">{T('S03_CHART_TITLE')}</p>{coast_chart()}</div>
{table(cells('S03_HEAD'), [cells(f'S03_ROW{i}') for i in (1, 2)], 'comparison h7 ps14')}
""",
    """다음은 모터 위치 제어 시험입니다. 조향 모터에는 한 바퀴를 4,096으로 나눠 읽는 절대 엔코더를 붙였습니다. 위 막대는 반 바퀴, 즉 2,048만큼 돌린 시험입니다. 목표에 닿자 2,055에서 출력을 끊었는데, 끊은 뒤에도 관성으로 1,450 정도, 약 0.35 바퀴를 더 돌고 멈췄습니다. 출력을 끊기만 해서는 원하는 자리에 세울 수 없다는 뜻입니다. 그래서 목표 자리에서 벗어나면 되밀어 그 자리를 지키는 위치 유지를 따로 시험했고, 10초 동안 끝 오차가 0이었습니다. 바퀴 모터는 전류를 4암페어로 제한한 채 위치를 유지하게 하고, 손으로 모터 축을 꽉 잡아 봤습니다. 12.9초 동안 드라이버 고장이나 과열 보호 동작 없이 버텼고, 손을 놓자 목표 자리로 돌아왔습니다. (전환)""",
    [(BENCH, '11-30 측정값 ④ 거리 시험: 조향(M) 목표 2,048 카운트, 2,055 에서 출력 차단, 그 뒤 약 1,450 카운트(약 0.35 회전) 더 돎; ⑥ 위치 유지 10 s, 끝 오차 0'),
     ('12-02 측정값 (총괄 기록 · week-16 16 장과 같은 출처)', '바퀴(L) 위치 유지 중 손으로 축을 잡음: 전류 제한 4 A, 12.9 s, FAULT 0 · 과열 정지(TSD) 0 · driver_status 0xC0, 놓자 목표로 복귀'),
     ('그림', '측정값으로 그린 막대(0–4,096 눈금, 파랑 = 출력으로 돈 구간, 주황 = 차단 뒤 관성) — 시간 기록 그래프가 아님(11-30 기록에는 움직이는 중 카운트가 없음)')],
    '그림 · 표: 2026-11-30 · 12-02 벤치 측정값')

# ----------------------------------------------------------------- 4 wheel speed
add(T('S04_TITLE'), '04  ' + T('S04_TITLE'), 55, f"""
<h2 class="headline">{T('S04_HEADLINE')}</h2>
<div class="sp14 grow">
<div class="stack spc14"><p class="panel-h">{T('S04_CHART_TITLE')}</p>{speed_chart()}</div>
<div class="stack spn14"><p>{T('S04_NOTE1')}</p><p>{T('S04_NOTE2')}</p></div>
</div>
""",
    """다음은 바퀴 모터 속도입니다. 엔코더 값이 한 번에 너무 크게 바뀌면 잘못 읽은 것으로 보고 버리는데, 이 한도를 주행 속도 상한에서 추정해 모터축 기준 초당 153바퀴로 두고 있었습니다. 그런데 출력을 0.74쯤으로 올리자 엔코더 값이 멈췄고, 그때 속도가 이 한도에 가까웠습니다. 그래서 바퀴 모터 하나를 부하 없이 직접 돌려 재 보니, 12볼트에서 출력 0.49일 때 초당 93바퀴, 최대 출력일 때 199.9바퀴였습니다. 배터리를 완충하면 13볼트라서 216.6바퀴로 환산했고, 여기에 1.25배 여유를 둬 새 한도를 271바퀴로 올렸습니다. 감속 뒤 바퀴 기준으로는 초당 21.3라디안이고, 같은 모터인 반대쪽 바퀴에도 같은 값을 넣었습니다. 주행할 때의 바퀴 속도 상한 8라디안은 그대로 둡니다. (전환)""",
    [(JUMP, '12-02 측정값: L 단독 · 무부하 · 12 V(구두 확인), duty 1.0 최고 199.9 rev/s(정상 198–199), duty 0.49 93 rev/s; 13 V 환산 216.6, × 1.25 → 바퀴 21.3 rad/s ≈ 모터축 271 rev/s(감속비 80 은 추정); 옛 점프 문턱 약 153 rev/s(1 ms 에 약 627 카운트); duty 0.74 부근부터 wheel_count 정지(그때 약 148 rev/s, 원인은 해석); R 은 재지 않고 L 값 적용(사용자 판단); wheel_rate_limit 8 rad/s 그대로'),
     ('그림', '측정값 막대(파랑 실측, 연파랑 13 V 환산, 주황 새 한도, 빨간 점선 이전 한도)')],
    '그림: 2026-12-02 벤치 측정값(무부하)과 환산')

# ----------------------------------------------------------------- 5 printed mounts
def part(src, alt, k):
    return f'<div class="pt14">{img(src, alt, None, "shot")}<h3>{T("S05_N" + k)}</h3><p>{T("S05_D" + k)}</p></div>'


add(T('S05_TITLE'), '05  ' + T('S05_TITLE'), 45, f"""
<h2 class="headline">{T('S05_HEADLINE')}</h2>
<div class="pts14 grow">
{part('h17_stack.png', 'Jetson과 메인보드를 위아래로 겹쳐 거는 거치대 3D 렌더, 옆면에 80 mm 팬', '1')}
{part('h17_encoder.png', '원통형 모터 뒤에 끼운 링 두 조각과 엔코더 보드 3D 렌더', '2')}
{part('h17_cap.png', '조향축 끝에 끼우는 자석 고정 캡 3D 렌더', '3')}
</div>
""",
    """모터를 차체에 달려면 보드와 엔코더를 고정할 부품이 필요해서 3D 프린트 부품 세 가지를 설계했습니다. 왼쪽은 Jetson과 메인보드를 겹쳐 거는 거치대입니다. 메인보드에 나사 구멍이 없어 걸쇠로 잡고, 80밀리미터 팬을 달았습니다. 가운데는 모터 뒤에 엔코더 보드를 붙이는 마운트로, 바퀴 모터용과 조향·승강 모터용 두 가지입니다. 선이 이미 납땜돼 있어 옆에서 링을 끼우고, 모터 통풍 구멍에 걸리는 키로 돌지 않게 했습니다. 오른쪽은 지름 10밀리미터 조향축 끝에 자석을 고정하는 캡으로, 구멍 지름을 세 가지로 출력해 맞는 것을 고릅니다. 그림은 모두 설계 렌더입니다. (전환)""",
    [(CAD + 'driver-fan-mount/', 'Jetson · 메인보드 거치대(걸쇠, 80 mm 팬), render_assembly_iso_fan_side.png'),
     (CAD + 'rs550-encoder-mount/README.md', 'mt = MT_DS V1.1.0(바퀴 L/R), kth = KTH_Enc V1.1.2(조향 M / 승강 H); 링 두 조각을 옆에서 끼움, 통풍 구멍 키로 회전 방지, render_kth_assembly.png'),
     (CAD + 'steer-shaft-magnet-cap/', '10 mm 조향축 자석 캡, 구멍 지름 3 종 출력, render_cap_fit_plate.png')],
    '그림: 3D 프린트 부품 설계 렌더')

# ----------------------------------------------------------------- 6 SLAM with unmapped boxes
_slam_vid = ('<div class="stack slvw14"><figure class="shot slv14"><video class="media" src="assets/s06_boxes.mp4" poster="assets/s06_boxes_poster.jpg" '
             'autoplay loop muted playsinline aria-label="공장 바닥을 위에서 본 영상. 왼쪽 흰 구역의 팔레트로 지게차가 들어가 팔레트를 들고, 주황 경로를 따라 오른쪽 초록 고리의 하역 칸에 내려놓은 뒤 보라 경로로 돌아옴. 왼쪽과 오른쪽 위의 베이지색 상자 넷은 지도를 만든 뒤 놓은 것"></video></figure>'
            + lgd(('line', C_APPROACH, T('S06_LEG_APPROACH')), ('line', C_TRANSPORT, T('S06_LEG_TRANSPORT')), ('line', C_RETURN, T('S06_LEG_RETURN')), ('ring', C_DROP, T('S06_LEG_DROP')), ('box', C_BOX, T('S06_LEG_BOX')))
            + '</div>')
if VIDEO:
    _s6 = f"""<div class="sl14 vid grow">
{_slam_vid}
<div class="stack slr14"><p class="slin14">{T('S06_INTRO')}</p>
<div class="stack slc14"><p class="panel-h">{T('S06_CHART_TITLE')}</p>{slam_chart()}{slam_legend()}</div>
<p class="note12">{T('S06_NOTE')}</p></div>
</div>"""
else:
    _s6 = f"""<p class="slin14">{T('S06_INTRO')}</p>
<div class="sl14 grow">
<div class="stack slc14"><p class="panel-h">{T('S06_CHART_TITLE')}</p>{slam_chart()}{slam_legend()}</div>
<div class="stack slr14"><p class="note12">{T('S06_NOTE')}</p></div>
</div>"""
add(T('S06_TITLE'), '06  ' + T('S06_TITLE'), 65, f"""
<h2 class="headline">{T('S06_HEADLINE')}</h2>
{_s6}
""",
    """다음은 SLAM 위치 정확도 시험입니다. 실제로는 지도를 만든 뒤에 짐이나 물건이 놓이는 일이 많습니다. 그래서 Isaac Sim에서 먼저 지도를 만들고, 그 지도에 없는 높이 1.5미터 상자 네 개를 놓은 뒤 같은 임무를 돌려, SLAM이 추정한 위치를 시뮬레이터의 실제 위치와 비교했습니다. 왼쪽 영상은 상자를 놓은 일자 배치 장면에서 한 번 운반하는 모습을 위에서 본 것이고, 베이지색 상자 네 개가 지도를 만든 뒤에 놓은 것입니다. 팔레트를 일자로 놓은 장면과 무작위로 놓은 장면에서 상자가 없을 때와 있을 때를 각각 네 번씩 돌렸고, 한 번에 약 113미터를 주행했습니다. 무작위 장면에 상자를 놓은 네 번은 두 번째 임무가 멈춰 약 60미터만 달렸습니다. 그래프는 주행 중 가장 컸던 위치 오차입니다. 상자가 없을 때 7.1센티미터와 5.0센티미터, 상자를 놓았을 때 6.2센티미터와 4.8센티미터로, 상자 때문에 커지지 않았습니다. 같은 조건끼리 짝을 지어 오차의 90번째 백분위수를 비교해도 변화가 0.8센티미터 줄거나 0.3센티미터 늘어난 범위로, 여덟 짝 모두 1센티미터 안이었습니다. (전환)""",
    [(SLAMACC, 'N(상자 없음) · O(지도에 없는 상자 4 개, 0.6 × 0.6 × 1.5 m) × line_m · random_m × seed 0–3, Isaac, 조사 지도 위 위치 추정(team_spec_quantized)'),
     (SLAMRAW, '세션별 applied position_max: N line 7.14 / 6.39 / 7.14 / 5.83, O line 5.45 / 5.89 / 6.21 / 5.31, N random 4.29 / 5.02 / 4.40 / 4.21, O random 4.78 / 4.24 / 4.27 / 4.30 cm → 장면별 최대 7.1 · 6.2 · 5.0 · 4.8; 바퀴 회전만 계산(odometry) 최대는 N 세션의 62.3 · 82.3 cm; path_m N · O line 약 111–114 m, N random 약 113 m, O random 약 60 m(두 번째 임무 멈춤, 원인 미확인); 짝별 p90 변화(O − N) −0.81 ~ +0.29 cm, 문턱 1 cm, 8/8 안'),
     ('그림', '최대 오차는 네 세션 중 가장 큰 값, O random 은 짧은 주행(약 60 m)의 값')]
    + ([(R14, 'd14w_O_line_m_s0/live/epoch_1/run/transport.mp4 (탑뷰, 143.0 s, sha256 3408abe80debeb82…, 임무 m1 done · 하역 오차 6.1 mm), 장면 line_m + 상자 넷(boxes_line_m.json, 결과 시험의 O 장면과 같은 sha256 8a0fbed9…), 조사 지도 line_m_team_spec_quantized_0ff9e3bdff13 에서 위치 추정; (60,0) 부터 1080 × 720 을 잘라 4 배속 · 960 px')] if VIDEO else []),
    '그림: Isaac Sim 위치 추정 오차(2026-11-30 시험)' + (', 영상: Isaac Sim 상자 장면 렌더' if VIDEO else ''))

# ----------------------------------------------------------------- 7 plan
add(T('S07_TITLE'), '07  ' + T('S07_TITLE'), 40, f"""
<h2 class="headline">{T('S07_HEADLINE')}</h2>
{table(cells('S07_HEAD'), [cells(f'S07_ROW{i}') for i in (1, 2, 3, 4, 5)], 'comparison h7 pl14')}
""",
    """다음 계획입니다. 바퀴 속도 제어를 벤치에서 시험하고 있고, 모터를 차체에 단 뒤 바닥에서 직진과 조향을 차의 센서와 줄자로 재겠습니다. 포크 승강은 바닥에 닿는 것을 감지해 기준 높이를 잡는 기능을 벤치 화면에 넣었고, 실물로 시험한 뒤 팔레트를 집고 놓는 높이에 맞춰 포크를 올리고 내리겠습니다. 지도는 LiDAR를 연결한 뒤 실제 공간을 직접 몰면서 만들고, 출발 자리를 지도에 등록하겠습니다. 방향 추정은 D435i 카메라 안의 자이로로 보정하는 방법을 시뮬레이션에서 비교하고 있습니다. 이것들을 붙여 12월 중 실제 차량으로 운반 임무를 하는 것이 목표입니다. 이상으로 발표를 마치겠습니다. 질문 있으시면 해 주시기 바랍니다.""",
    [(f'{ROBOT} docs/plans/2026-12-03-lift-homing-bench-procedure.md', '승강 바닥 감지 원점 잡기, 벤치 화면 구현 · 실물 시험 전'),
     (f'{ROBOT} docs/plans/2026-12-03-real-survey-map.md', '수동 주행 스캔 · 바퀴 기록 → 실제 지도 · 출발 자리'),
     (f'{ROBOT} docs/plans/2026-12-02-gyro-g4-measurement.md', 'D435i 자이로 방향 보정 시뮬 비교 진행 중(결과 전)'),
     ('총괄 (2026-12-03)', '12 월 중 실제 차량 운반 임무 목표, 06 · 09 후보 장을 이 표로 접음')],
    '표: 다음 계획')


TITLE = '14주차 자율 지게차 개발'
TOTAL = 375


def build():
    assert len(slides) == 8, len(slides)
    assert sum(s['seconds'] for s in slides) == TOTAL, sum(s['seconds'] for s in slides)
    sections = []
    script = [f'# {TITLE} · 발표 원고', '',
              f'{len(slides)}장 · 시간 배분 합계 {TOTAL//60}분 {TOTAL%60}초. 쪽별 배정 시간은 발표 연습 후 조정한다.', '',
              '기준일: 2026-12-03. 2–4쪽은 차체에서 뗀 모터의 벤치 측정(2026-11-30 · 12-02), 5쪽은 설계 렌더, 6쪽은 Isaac 시뮬레이션 결과다(SOURCES.md). '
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
