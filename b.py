import random
import time
import pyxel

# 画面サイズ
W = 160
H = 120
CELL = 8

# グリッドのマス数
GRID_W = W // CELL
GRID_H = H // CELL

# スネークの初期状態
snake = [(10, 7), (9, 7), (8, 7)]
dx = 1
dy = 0

# エサをリストにまとめる（move: 勝手に動くかどうかのフラグを追加）
foods = [
    {"pos": (5, 5), "color": 8, "point": 1, "grow": 1, "move": False},  # 赤りんご
    {"pos": (15, 5), "color": 12, "point": 2, "grow": 2, "move": True}, # 青りんご（動く）
]

# ゲーム状態
score = 0
grow_count = 0
last_move_time = time.time()


def get_random_pos():
    """スネークや他のエサと重ならないランダムな座標を返す"""
    food_positions = [f["pos"] for f in foods]
    while True:
        x = random.randrange(GRID_W)
        y = random.randrange(GRID_H)
        if (x, y) not in snake and (x, y) not in food_positions:
            return (x, y)


def move_food(food):
    """エサを上下左右の空いているマスへ1マス動かす"""
    fx, fy = food["pos"]
    other_foods = [f["pos"] for f in foods if f is not food]
    
    # 上下左右の移動候補をシャッフル
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    random.shuffle(directions)
    
    for mx, my in directions:
        nx, ny = fx + mx, fy + my
        # 画面内 かつ スネーク・他のエサと重ならない場所なら移動
        if (
            0 <= nx < GRID_W
            and 0 <= ny < GRID_H
            and (nx, ny) not in snake
            and (nx, ny) not in other_foods
        ):
            food["pos"] = (nx, ny)
            break


def update():
    global dx, dy, last_move_time, score, grow_count

    cur_dx = snake[0][0] - snake[1][0]
    cur_dy = snake[0][1] - snake[1][1]

    if pyxel.btnp(pyxel.KEY_LEFT) and cur_dx != 1:
        dx, dy = -1, 0
    if pyxel.btnp(pyxel.KEY_RIGHT) and cur_dx != -1:
        dx, dy = 1, 0
    if pyxel.btnp(pyxel.KEY_UP) and cur_dy != 1:
        dx, dy = 0, -1
    if pyxel.btnp(pyxel.KEY_DOWN) and cur_dy != 1:
        dx, dy = 0, 1

    now = time.time()
    if now - last_move_time < 0.1:
        return
    last_move_time = now

    head_x, head_y = snake[0]
    new_x = head_x + dx
    new_y = head_y + dy

    body_to_check = snake if grow_count > 0 else snake[:-1]

    if (
        new_x < 0
        or new_x >= GRID_W
        or new_y < 0
        or new_y >= GRID_H
        or (new_x, new_y) in body_to_check
    ):
        return

    snake.insert(0, (new_x, new_y))

    # エサの判定と移動
    for food in foods:
        # 1. スネークがエサを食べた場合
        if (new_x, new_y) == food["pos"]:
            score += food["point"]
            grow_count += food["grow"]
            food["pos"] = get_random_pos()
            continue  # 食べた直後は移動させない

        # 2. 動く設定のエサなら移動させる
        if food["move"]:
            move_food(food)
            # エサ側からスネークの頭に飛び込んできた場合も食べた判定にする
            if (new_x, new_y) == food["pos"]:
                score += food["point"]
                grow_count += food["grow"]
                food["pos"] = get_random_pos()

    if grow_count > 0:
        grow_count -= 1
    else:
        snake.pop()


def draw():
    pyxel.cls(0)

    for food in foods:
        fx, fy = food["pos"]
        pyxel.rect(fx * CELL, fy * CELL, CELL, CELL, food["color"])

    for i, (x, y) in enumerate(snake):
        color = 11 if i == 0 else 7
        pyxel.rect(x * CELL, y * CELL, CELL, CELL, color)

    pyxel.text(0, 0, f"score: {score}", 7)


pyxel.init(W, H, title="Snake Sample")
pyxel.run(update, draw)
