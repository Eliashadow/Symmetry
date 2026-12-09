'''
graphic interface. TEST
'''
import tkinter as tk
from tkinter import messagebox
from bot import (
    get_bot_move,
)
from symmetry_group import symmetry_group
from rules import (check_game,
                build_lines_by_cell,
                get_cell_priority,
                get_winning_lines)
from interface import (create_board, input_validation)
from config import (X, O, EMPTY)

#пока робе але трохи криво, розкидала собі тудушок ше будуть правки

# ==========================================GLOBAL
state = {}


# ==========================================FUNCS

def show(cur_frame, prev_frame=None):
    '''
    shows frame
    '''
    if prev_frame:
        prev_frame.pack_forget()
    cur_frame.pack()


def new_game():
    '''
    creates botgame
    '''
    ok, res = input_validation(e_m.get(), e_n.get(), e_k.get(), x_o.get(), t_b.get())
    if not ok:
        messagebox.showerror('Error', res)
        return
    m, n, k, player, board_type = res
    torus = board_type == 'torus'
    state['board'] = create_board(m, n)

    for w in the_game.winfo_children():
        w.destroy()
    buts = []
    for r in range(m):
        row = []
        for c in range(n):
            b = tk.Button(the_game, width=2,
                          command=lambda r=r, c=c: click_ttt(r, c))
            b.grid(row=r, column=c)
            row.append(b)
        buts.append(row)
    state['buts'] = buts

    state['player'] = player
    state['torus'] = torus
    state['bot_symbol'] = O if player == X else X
    winning_lines = get_winning_lines(m, n, k, torus)
    state['winning_lines'] = winning_lines
    state['cell_lines'] = build_lines_by_cell(m, n, winning_lines)
    state['cell_priority'] = get_cell_priority(m, n, winning_lines)
    state['valid_symmetries'] = symmetry_group(m, n, torus)
    state['cache_table'] = {}

    show(bot, bot_set)
    if player == O:
        move = get_bot_move(
            state['board'],
            state['bot_symbol'],
            state['cache_table'],
            state['valid_symmetries'],
            state['cell_lines'],
            state['cell_priority'],
            state['winning_lines'],
            state['torus'],
        )
        if move is not None:
            put(move[0], move[1], state['bot_symbol'])


def put(r, c, symbol):
    '''
    changes button
    '''
    state['board'][r][c] = symbol
    state['buts'][r][c].config(text=symbol)


def game_over():
    '''
    checks game
    '''
    result = check_game(state['board'], state['winning_lines'])
    if result == 'ongoing':
        return False
    messagebox.askquestion('Game over', result+'\nRetry the game?') # default=['Retry', 'Return to menu']
    show(menu, bot)
    return True


def click_ttt(r, c):
    '''
    when click on grid
    '''
    if state['board'][r][c] != EMPTY:
        return
    put(r, c, state['player'])
    if game_over():
        return

    move = get_bot_move(
        state['board'],
        state['bot_symbol'],
        state['cache_table'],
        state['valid_symmetries'],
        state['cell_lines'],
        state['cell_priority'],
        state['winning_lines'],
        state['torus'],
    )
    if move is not None:
        put(move[0], move[1], state['bot_symbol'])
        game_over()

# ==========================================ROOT
root = tk.Tk() #main window
root.title('test')
root.geometry('300x300') #normal size soon

# ==========================================MENU
menu = tk.Frame(root, height=300, width=300)
menu.grid_propagate(False)
#
tk.Label(menu, text='test 2').grid()
#
tk.Button(menu, text='pvp (comming soon)').grid()
tk.Button(menu, text='bot game',command=lambda: show(bot_set, menu)).grid()
tk.Button(menu, text='calculate (comming soon)',\
command=lambda: messagebox.showerror("lazy", "Will be added soon.") ).grid() #add. lol
#
tk.Label(menu, text='made by fpn yesyesyes').grid()

# ==========================================SETTING
bot_set = tk.Frame(root, height=300, width=300)
bot_set.grid_propagate(False)
#
tk.Label(bot_set, text='setting').grid()
tk.Label(bot_set, text='m:').grid()
#
e_m = tk.Entry(bot_set)
e_m.grid()
tk.Label(bot_set, text='n:').grid()
e_n = tk.Entry(bot_set)
e_n.grid()
tk.Label(bot_set, text='k:').grid()
e_k = tk.Entry(bot_set)
e_k.grid()
#
t_b = tk.StringVar(bot_set, 'board')
tk.Radiobutton(bot_set, text='torus', variable=t_b, value='torus').grid()
tk.Radiobutton(bot_set, text='board', variable=t_b, value='board').grid()
x_o = tk.StringVar(bot_set, X)
tk.Radiobutton(bot_set, text='X', variable=x_o, value=X).grid()
tk.Radiobutton(bot_set, text='O', variable=x_o, value=O).grid()
#
tk.Button(bot_set, text='play', command=new_game).grid()
tk.Button(bot_set, text='menu', command=lambda: show(menu, bot_set)).grid()
#here ab for poya, warning about nxm>=16 and pvp mode settings
#checking what type of setting

# ==========================================BOT
bot = tk.Frame(root,height=300, width=300)
tk.Label(bot, text='yaygame').grid()
#wanna add win count, your turn bot turn, bg changing
#back to meu button
#when win - show proper sign
the_game = tk.Frame(bot)
the_game.grid()

# ==========================================CALC
#cool visu should be here
#prolly with plotly/matplotlib


# ==========================================PVP

# not in priority
# first visu


# ==========================================START
show(menu)
root.mainloop()

#more: make valid bg frames and positions
