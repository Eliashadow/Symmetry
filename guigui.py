'''
graphic interface on ursina. TESTtttttttt
'''

#:))))))
import math
from time import perf_counter
from collections import Counter
from ursina import *
from PIL import Image, ImageDraw
from bot import (get_bot_move, check_win)
from rules import (get_winning_lines, build_lines_by_cell, get_cell_priority)
from symmetry_group import symmetry_group
from interface import (create_board, input_validation)
from config import (X, O, EMPTY)
from analytics import (
    get_naive_bot_move,
    get_session_analytics,
    plot_bot_time,
    plot_compression,
    plot_polya,
    plot_torus,
)

# ==========================================GLOBAL
state = {"games":{}}

# ---colors
BG = color.hex('#F5F5F5')
TEXT = color.hex('#333333')
BUTTON = color.hex('#009966')
PANEL_BUTTON = color.azure
GROUP = '#313244'
CELL = color.hex('#DDDDDD')
CELL_HOVER = color.hex('#BBBBBB')
TORUS_CELL = color.white
TORUS_HOVER = color.hsv(0, 0, .8)
BASE = color.hex('#888888')
WIN = color.hex('#F2C94C')
WIN_LINE = color.hex('#333333')
MARKED = color.white
X_HEX = '#E05A6D'
O_HEX = '#3A7BD5'


# ==========================================FUNCS

def show(cur_frame, prev_frame=None):
    '''
    changing framessss
    '''
    if prev_frame:
        prev_frame.enabled = False
    cur_frame.enabled = True
    board3d.enabled = bot.enabled #3d stuff lives outside camera.ui


def error(text):
    '''
    if error ocurs, messages down below :)))
    '''
    print_on_screen(text, color=WIN_LINE, position=(0, -.44), origin=(0, 0), duration=2)

def step(t, d, o_t, o_t2, k_check=False):
    '''
    for this stuff
    < m > <n > < k >
    '''
    int_t = int(t.text)
    int_ot =int(o_t.text)
    int_ot2 =int(o_t2.text)
    hi= max((int_ot, int_ot2)) if k_check else 10
    lo= min((int_ot, int_ot2)) if k_check else 1
    v = int_t + d

    if lo <= v <= hi:
        t.text = str(v)
        if not k_check:
            if int_ot2>max(v, int_ot):
                o_t2.text = str(max(v, int_ot))
            elif int_ot2<min(v, int_ot):
                o_t2.text = str(min(v, int_ot))
    else:
        text = f'cant be higher than {hi}!' if d>0 else f'cant be lower than {lo}!'
        print_on_screen(text, position=(0, -.44), origin=(0, 0), duration=2)


def make_texture(symbol):
    '''
    picture of x or o, drawn in code so no png files are needed
    '''
    img = Image.new('RGBA', (256, 256), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)
    if symbol == X:
        draw.line((60, 60, 196, 196), fill=X_HEX, width=34)
        draw.line((196, 60, 60, 196), fill=X_HEX, width=34)
    else:
        draw.ellipse((58, 58, 198, 198), outline=O_HEX, width=30)
    return Texture(img)


def make_cell(r, c, position, size):
    '''
    one clickable 3d cell
    '''
    cell = Button(parent=board3d, model='quad', color=CELL, highlight_color=CELL_HOVER,
                  position=position, scale=(size, size),
                  on_click=Func(click_ttt, r, c))
    return cell

# ==========================================DATA FUNCS
def open_data():
    """
    every time we come to data: tabs are made again, so new games show up
    """
    for e in data_tabs.children[:] + tab_content.children[:]:
        destroy(e)
    show(data, menu)
    if not state['games']:
        Text('no games yet, go play!', parent=tab_content, origin=(0, 0), color=TEXT, scale=1.5)
        return
    tabs = ButtonGroup(['all'] + [str(i) for i in state['games']], default='all',
                       parent=data_tabs, x=-.45, y=.37, max_x=12)
    tabs.on_value_changed = lambda: open_tab(tabs.value)
    open_tab('all')


def open_tab(v):
    """
    data tabs contents
    """
    for e in tab_content.children[:]:
        destroy(e)
    if v == 'all':
        overall_stats()
    else:
        game_tab(int(v))

#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
def overall_stats():
    """
    all games together. ADD MORE DATA HERE!!!!!
    """
    games = list(state['games'].values())
    vs_bot = [g for g in games if g['mode'] == 'bot']
    pvp = [g for g in games if g['mode'] == 'pvp']
    res = Counter(g.get('result') for g in games)
    wins = [g for g in vs_bot if g.get('result') == 'win']
    rate = f'{100*len(wins)/len(vs_bot):.0f}%' if vs_bot else '-'
    sizes = Counter((g['m'], g['n'], g['k']) for g in games)
    (pm, pn, pk), times = sizes.most_common(1)[0]
    lines = [
        f'games played: {len(games)}',
        '',
        f'vs bot: {len(vs_bot)}   win {res["win"]}  lose {res["lose"]}\
              draw {sum(1 for g in vs_bot if g.get("result") == "draw")}   win rate {rate}',
        f'pvp: {len(pvp)}   player 1 {res["p1"]}  player 2 {res["p2"]}\
              draw {sum(1 for g in pvp if g.get("result") == "draw")}',
        f'chose {X}: {sum(1 for g in vs_bot if g["player"] == X)}\
               chose {O}: {sum(1 for g in vs_bot if g["player"] == O)}',
        f'board: {sum(1 for g in games if g["board_type"] == "board")}\
               torus: {sum(1 for g in games if g["board_type"] == "torus")}',
        f'favourite size: {pm}x{pn}, k={pk} ({times} games)',
        f'average game: {sum(len(g["moves"]) for g in games)/len(games):.1f} moves',
        f'fastest win vs bot: {min(len(g["moves"]) for\
             g in wins)} moves' if wins else 'fastest win vs bot: -',]
    Text('\n'.join(lines), parent=tab_content, origin=(-.5, .5), x=-.45, y=.28, color=TEXT)


def game_tab(n):
    """
    one game: info on the left, board snapshot on the right
    """
    g = state['games'][n]
    result = {'win': 'you won', 'lose': 'bot won', 'p1': 'player 1 won',
              'p2': 'player 2 won', 'draw': 'draw'}.get(g.get('result'), '-')
    lines = [
        f'game {n}',
        f'mode: {g["mode"]}',
        f'{g["board_type"]} {g["m"]}x{g["n"]}, k={g["k"]}',
        f'result: {result}',
        f'time: {g.get("time", "-")} s',
        f'moves: {len(g["moves"])}',
    ]
    Text('\n'.join(lines), parent=tab_content, origin=(-.5, .5), x=-.45, y=.28, color=TEXT)
    state['snap'] = len(g['moves'])
    snap = Entity(parent=tab_content)
    label = Text('', parent=tab_content, origin=(0, 0), x=.22, y=-.33, color=TEXT)
    Button(text='-', parent=tab_content, color=BUTTON, scale=.05, x=.1, y=-.33,
           on_click=lambda: snap_step(g, snap, label, -1))
    Button(text='+', parent=tab_content, color=BUTTON, scale=.05, x=.34, y=-.33,
           on_click=lambda: snap_step(g, snap, label, 1))
    draw_snapshot(g, snap, label)


def snap_step(g, snap, label, d):
    """
    walk through moves of the game
    """
    if 0 <= state['snap'] + d <= len(g['moves']):
        state['snap'] += d
        draw_snapshot(g, snap, label)


def draw_snapshot(g, snap, label):
    """
    flat board after first state['snap'] moves (for torus its the flat projection)
    """
    for e in snap.children[:]:
        destroy(e)
    m, n = g['m'], g['n']
    board = create_board(m, n)
    for r, c, sym in g['moves'][:state['snap']]:
        board[r][c] = sym
    s = min(.07, .45 / max(m, n))
    for r in range(m):
        for c in range(n):
            sym = board[r][c]
            Entity(parent=snap, model='quad', scale=s*.92,
                   position=(.22 + c*s - (n-1)*s/2, (m-1)*s/2 - r*s),
                   color=CELL if sym == EMPTY else MARKED,
                   texture=None if sym == EMPTY else state['tex'][sym])
    label.text = f'move {state["snap"]}/{len(g["moves"])}'


# ==========================================GAME OVER FUNCS
def winning_line(move):
    """
    the line that just won
    """
    r, c = move
    sym = state['board'][r][c]
    for line in state['cell_lines'][move]:
        if all(state['board'][a][b] == sym for a, b in line):
            return line
    return []


def strike(line):
    """
    flat board: line across the winning cells. torus: winning cells go gold (straight line cant lie on a donut)
    """
    if state['torus']:
        for a, b in line:
            state['buts'][a][b].color = WIN
            state['buts'][a][b].highlight_color = WIN
        return
    cells = [state['buts'][a][b].position for a, b in line]
    p, q = max(((p, q) for p in cells for q in cells), key=lambda pq: (pq[0] - pq[1]).length())
    d = q - p
    Entity(parent=board3d, model='quad', color=WIN_LINE, position=(p + q) / 2 + Vec3(0, 0, -.05),
           scale=(d.length() + .6, .12), rotation_z=-math.degrees(math.atan2(d.y, d.x)))


def turn_text():
    """
    whose turn in pvp
    """
    who = 'player 1' if state['turn'] == X else 'player 2'
    return f'{who} ({state["turn"]}) turn'


def make_board(m_, n):
    '''
    flat 3d board
    '''
    buts = []
    Entity(model='cube', scale=(n+n//4, m_+m_//4, 0.3), parent=board3d, color=BASE, z=.2)
    for r in range(m_):
        row = []
        for c in range(n):
            row.append(make_cell(r, c, (c - (n-1)/2, (m_-1)/2 - r, 0), .9))
        buts.append(row)
    camera.position = (0, 0, -max(m_, n) * 3.2)
    return buts


def torus_point(u, v, R, a):
    '''
    point on donut surface
    '''
    return Vec3((R + a*math.cos(v)) * math.cos(u),
                (R + a*math.cos(v)) * math.sin(u),
                a*math.sin(v))


# def shade(u, v):
#     '''
#     fake light: parts facing up-left are brighter, so it looks round
#     '''
#     # normal = Vec3(math.cos(v)*math.cos(u), math.cos(v)*math.sin(u), math.sin(v))
#     # light = max(0, normal.dot(Vec3(-.5, .6, -.6).normalized()))
#     return color.hsv(0, 0, .5 + .45)


def make_torus(m, n):
    '''
    torus board: rows go around the big ring, columns around the tube.
    every cell is a curved piece of the donut surface
    '''
    R, a = 2.3, 1
    du, dv = 2*math.pi/m, 2*math.pi/n
    gap, parts = .06, 8
    ring = [Vec3(R*math.cos(t), R*math.sin(t), 0) for t in [i * 2*math.pi / 48 for i in range(49)]]
    Entity(parent=board3d, model=Pipe(base_shape=Circle(32, radius=a*.97), path=ring, cap_ends=False),
           color=BASE, double_sided=True) #dark donut under the cells, seen in gaps
    buts = []
    for r in range(m):
        row = []
        for c in range(n):
            u0, v0 = r*du + gap*du, c*dv + gap*dv
            su, sv = du*(1 - 2*gap) / parts, dv*(1 - 2*gap) / parts
            verts, cols, uvs, tris = [], [], [], []
            for i in range(parts + 1):
                for j in range(parts + 1):
                    u, v = u0 + i*su, v0 + j*sv
                    verts.append(torus_point(u, v, R, a))
                    # cols.append(shade(u, v))
                    uvs.append((j / parts, i / parts)) #so the picture bends with the cell
            for i in range(parts):
                for j in range(parts):
                    p0 = i*(parts + 1) + j
                    p1, p2, p3 = p0 + 1, p0 + parts + 1, p0 + parts + 2
                    tris += [p0, p2, p1, p1, p2, p3]
            cell = Button(parent=board3d, model=Mesh(vertices=verts, triangles=tris,\
                 colors=cols, uvs=uvs),
                          color=TORUS_CELL, highlight_color=TORUS_HOVER,
                          collider='mesh', double_sided=True, on_click=Func(click_ttt, r, c))
            row.append(cell)
        buts.append(row)
    camera.position = (0, 0, -(R + a) * 4)
    return buts


def new_game():
    '''
    creates game
    '''
    ok, res = input_validation(text_m.text, text_n.text, text_k.text, x_o.value, t_b.value)
    if not ok:
        error(res)
        return
    m, n, k, player, board_type = res
    mode = pvp_bot.value
    if mode == 'pvp':
        player = X #in pvp x always starts
    state['board'] = create_board(m, n)
    state['over'] = False
    state['paused'] = False

    for e in board3d.children[:]:
        destroy(e)
    board3d.rotation = (0, 0, 0)

    torus = board_type == 'torus'
    if torus:
        state['buts'] = make_torus(m, n)
        board3d.rotation_x = -35 #tilt so it looks 3d
    else:
        state['buts'] = make_board(m, n)

    state["game_n"] = state.get("game_n", 0) + 1
    state['player'] = player
    state['bot_symbol'] = O if player == X else X
    state['torus'] = torus
    state['winning_lines'] = get_winning_lines(m, n, k, torus)
    state['cell_lines'] = build_lines_by_cell(m, n, state['winning_lines'])
    state['cell_priority'] = get_cell_priority(m, n, state['winning_lines'])
    state['valid_symmetries'] = symmetry_group(m, n, torus)
    state['cache_table'] = {}
    state['mode'] = mode
    state['turn'] = X
    state['start'] = perf_counter()
    state["games"][state["game_n"]] = {
        'm': m, 'n': n, 'k': k, 'player': player, 'mode': mode,
        'board_type': board_type, 'moves': [], 'bot_logs': []
    }
    game_label.text = f'Game: {state["game_n"]}'
    who_plays.text = turn_text() if mode == 'pvp' else f'you: {player}   bot: {state["bot_symbol"]}'
    retry_btn.enabled = False

    show(bot, bot_set)
    if mode == 'bot' and player == O:
        bot_turn()


def bot_turn():
    '''
    bot makes move
    '''
    g = state['games'][state['game_n']]
    m, n = g['m'], g['n']

    t0 = perf_counter()

    move = get_bot_move(state['board'], state['bot_symbol'], state['cache_table'],
                        state['valid_symmetries'], state['cell_lines'], state['cell_priority'],
                        state['winning_lines'], state['torus'])

    time_diff = perf_counter() - t0

    time_naive = None
    if m * n <= 9:
        board_copy = [row[:] for row in state['board']]
        t1 = perf_counter()
        get_naive_bot_move(board_copy, state['bot_symbol'], state['cell_lines'])
        time_naive = perf_counter() - t1

    if move:
        g['bot_logs'].append({
            'turn': len(g['moves']) + 1,
            'time_diff': time_diff,
            'time_naive': time_naive,
        })
        put(move[0], move[1], state['bot_symbol'])
    return move


def put(r, c, symbol):
    '''
    changes cell
    '''
    state['board'][r][c] = symbol
    state['buts'][r][c].texture = state['tex'][symbol]
    state["games"][state["game_n"]]['moves'].append((r, c, symbol))



def close_panel(then):
    '''
    closes game over window and does next thing
    '''
    destroy(state['panel'])
    state['paused'] = False
    then()


def game_over(move):
    '''
    checks game after move. result goes on top, no window
    '''
    r, c = move
    sym = state['board'][r][c]
    g = state['games'][state['game_n']]
    if check_win(state['board'], state['cell_lines'], move):
        strike(winning_line(move))
        if state['mode'] == 'pvp':
            g['result'] = 'p1' if sym == X else 'p2'
            result = 'player 1 wins!' if sym == X else 'player 2 wins!'
        else:
            g['result'] = 'win' if sym == state['player'] else 'lose'
            result = 'you win!' if sym == state['player'] else 'bot wins'
    elif all(cell != EMPTY for row in state['board'] for cell in row):
        g['result'] = 'draw'
        result = 'draw'
    else:
        return False
    g['time'] = round(perf_counter() - state['start'], 1)
    state['over'] = True
    who_plays.text = f'{result}   ({g["time"]} s)'
    retry_btn.enabled = True
    return True


def click_ttt(r, c):
    '''
    when click on grid
    '''
    if state['over'] or state['paused'] or state['board'][r][c] != EMPTY:
        return
    if state['mode'] == 'pvp':
        put(r, c, state['turn'])
        if game_over((r, c)):
            return
        state['turn'] = O if state['turn'] == X else X
        who_plays.text = turn_text()
        return
    put(r, c, state['player'])
    if game_over((r, c)):
        return
    move = bot_turn()
    if move:
        game_over(move)


def abandon():
    '''
    player left in the middle: this game doesnt count, current game data is cleared
    '''
    del state['games'][state['game_n']]
    state['game_n'] -= 1
    for key in list(state):
        if key not in ('games', 'game_n', 'tex'):
            del state[key]
    for e in board3d.children[:]:
        destroy(e)
    show(menu, bot)


def quit_game():
    '''
    quit button in game. asks first if game is still going
    '''
    if state.get('over', True):
        show(menu, bot)
        return
    state['paused'] = True
    state['panel'] = WindowPanel(
        title='Quit?',
        content=(
            Text('Are you sure you want to quit?\nThis game will not be saved.'),
            Button(text='Yes', color=PANEL_BUTTON, on_click=lambda: close_panel(abandon)),
            Button(text='No', color=PANEL_BUTTON, on_click=lambda: close_panel(lambda: None)),
        ),
        popup=True,
    )


def update():
    '''
    hold right mouse to spin the board
    '''
    if bot.enabled and mouse.right and not state.get('paused'):
        board3d.rotation_y -= mouse.velocity[0] * 300
        board3d.rotation_x += mouse.velocity[1] * 300


def lazy():
    '''
    for buttons that are not done yet
    '''
    error('Will be added soon.')

# ==========================================ROOT
app = Ursina(title='test', size=(600, 600), editor_ui_enabled=False) #main window
window.color = BG

# ==========================================CALC
calc = Entity(parent=camera.ui, enabled=False)
Text('analytics', color=TEXT, parent=calc, origin=(0, 0), y=.45, scale=1.5)
Button(color=BUTTON, text='quit', parent=calc, scale=(.15, .06), x=-.38, y=.44,
       on_click=lambda: show(menu, calc))
calc_tabs = Entity(parent=calc)
calc_content = Entity(parent=calc)
calc_plot = Entity(parent=calc)


def show_plot(key, paths):
    for e in calc_plot.children[:]:
        destroy(e)
    img = Image.open(paths[key])
    w, h = img.size
    ratio = min(.92 / w, .56 / h)
    Entity(parent=calc_plot, model='quad', texture=Texture(img),
           scale=(w * ratio, h * ratio), y=-.03)


def open_calc():
    for e in calc_tabs.children[:] + calc_content.children[:] + calc_plot.children[:]:
        destroy(e)
    show(calc, menu)

    if state['games']:
        last_id = max(state['games'])
        g = state['games'][last_id]
        m, n, k = g['m'], g['n'], g['k']
        torus = g['board_type'] == 'torus'
        bot_logs = g.get('bot_logs', [])
        header = f'game {last_id}: {g["board_type"]} {m}x{n}, k={k}'
    else:
        m, n, k, torus, bot_logs = 3, 3, 3, False, None
        header = 'default: board 3x3, k=3 (play vs bot for session logs)'

    stats = get_session_analytics(m, n, k, torus=torus, bot_logs=bot_logs)
    paths = {
        'bot time': plot_bot_time(stats),
        'polya': plot_polya(stats),
        'compression': plot_compression(stats),
        'torus': plot_torus(stats),
    }

    sym = stats['symmetry']
    cnt = stats['counting']
    order = sym['torus_order'] if torus else sym['board_order']
    footer = f'|G|={order}   burnside: {cnt["burnside"]}   polya legal: {cnt["polya_legal"]}'
    if stats['bfs']:
        b_raw = stats['bfs']['without_symmetry']['positions']
        b_sym = stats['bfs']['with_symmetry']['positions']
        footer += f'   bfs: {b_raw} -> {b_sym}'

    Text(header, parent=calc_content, origin=(0, 0), y=.30, color=TEXT, scale=.85)
    Text(footer, parent=calc_content, origin=(0, 0), y=-.38, color=TEXT, scale=.8)

    tabs = ButtonGroup(['bot time', 'polya', 'compression', 'torus'], default='bot time',
                       parent=calc_tabs, x=-.34, y=.37)
    tabs.on_value_changed = lambda: show_plot(tabs.value, paths)
    show_plot('bot time', paths)

# ==========================================MENU
menu = Entity(parent=camera.ui)
#
Text('TIC-TAC-TOE',color=TEXT, parent=menu, origin=(0, 0), y=.3, scale=2)
#
Button(color=BUTTON, text='PLAY', parent=menu,\
     scale=(.5, .08), y=.12, on_click=lambda: show(bot_set, menu))
Button(color=BUTTON,text='calculate', parent=menu, scale=(.5, .08), y=.02, on_click=open_calc)
Button(color=BUTTON,text='data', parent=menu, scale=(.5, .08), y=-.08, on_click=open_data)
Button(color=BUTTON,text='quit', parent=menu, scale=(.5, .08), y=-.18, on_click=application.quit)
#
Text('made by fpn yesyesyes', color=TEXT, parent=menu, origin=(0, 0), y=-.3)

# ==========================================SETTING
bot_set = Entity(parent=camera.ui, enabled=False)
#
Text('setting', color=TEXT,parent=bot_set, origin=(0, 0), y=.43, scale=1.5)
#m n k
Text('m', color=TEXT, parent=bot_set, origin=(0, 0), x=-.25, y=.33)
Text('n', color=TEXT, parent=bot_set, origin=(0, 0), x=-.25, y=.25)
Text('k', color=TEXT, parent=bot_set, origin=(0, 0), x=-.25, y=.17)
text_m=Text('3', color=TEXT,parent=bot_set, origin=(0, 0), y=.33)
text_n=Text('3',color=TEXT, parent=bot_set, origin=(0, 0), y=.25)
text_k=Text('3',color=TEXT, parent=bot_set, origin=(0, 0), y=.17)

Button(color=BUTTON,text='-', parent=bot_set,\
     scale=.06, x=-.12, y=.33, on_click=lambda: step(text_m, -1, text_n, text_k))
Button(color=BUTTON,text='+', parent=bot_set,\
     scale=.06, x=.12, y=.33, on_click=lambda: step(text_m, 1, text_n, text_k))
Button(color=BUTTON,text='-', parent=bot_set,\
     scale=.06, x=-.12, y=.25, on_click=lambda: step(text_n, -1, text_m, text_k))
Button(color=BUTTON,text='+', parent=bot_set,\
     scale=.06, x=.12, y=.25, on_click=lambda: step(text_n, 1, text_m, text_k))
Button(color=BUTTON,text='-', parent=bot_set,\
     scale=.06, x=-.12, y=.17, on_click=lambda: step(text_k, -1, text_n, text_m, True))
Button(color=BUTTON,text='+', parent=bot_set,\
     scale=.06, x=.12, y=.17, on_click=lambda: step(text_k, 1, text_n, text_m, True))

t_b = ButtonGroup(('torus', 'board'),color=GROUP, default='board', parent=bot_set, x=-.09, y=.07)
x_o = ButtonGroup((X, O),color=GROUP, default=X, parent=bot_set, x=-.03, y=-.03)
pvp_bot= ButtonGroup(('bot', 'pvp'),color=GROUP, default='bot', parent=bot_set, x=-.07, y=-.13)
#
Button(color=BUTTON,text='play', parent=bot_set, scale=(.3, .08), y=-.27, on_click=new_game)
Button(color=BUTTON,text='menu', parent=bot_set,\
     scale=(.3, .08), y=-.37, on_click=lambda: show(menu, bot_set))

# ==========================================BOT
bot = Entity(parent=camera.ui, enabled=False)
game_label=Text('', color=TEXT,parent=bot, origin=(0, 0), y=.45, scale=1.5)
who_plays=Text('', color=TEXT,parent=bot, origin=(0, 0), y=.38, scale=1.2)
retry_btn=Button(color=BUTTON,text='retry',\
     parent=bot, scale=(.15, .06), x=.38, y=.44, on_click=new_game, enabled=False)
Button(color=BUTTON,text='quit', parent=bot, scale=(.15, .06), x=-.38, y=.44, on_click=quit_game)

board3d = Entity(enabled=False)
state['tex'] = {X: make_texture(X), O: make_texture(O)}


# ==========================================DATA
data = Entity(parent=camera.ui, enabled=False)
Text('data', color=TEXT, parent=data, origin=(0, 0), y=.45, scale=1.5)
Button(color=BUTTON,text='quit',\
 parent=data, scale=(.15, .06), x=-.38, y=.44, on_click=lambda: show(menu, data))
data_tabs = Entity(parent=data) #tabs live here
tab_content = Entity(parent=data) #what the chosen tab shows

#really raw stuff need more data



# ==========================================START
def run_gui(m: int = 3, n: int = 3, k: int = 3, player: str = X, torus: bool = False) -> None:
    """
    Start gui for main
    """
    text_m.text = str(m)
    text_n.text = str(n)
    text_k.text = str(k)
    x_o.value = player
    t_b.value = 'torus' if torus else 'board'
    show(menu)
    app.run()


if __name__ == '__main__':
    run_gui()

#more: make valid bg frames and positions
#AND COLORS
#and frames
