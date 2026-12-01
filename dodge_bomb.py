import math
import os
import pygame as pg
import random
import sys
import time


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, 5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (5, 0),
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def check_bound(rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数: こうかとんrect か 爆弾rect (Surfaceでない)
    戻り値: タプル (横方向の判定, 縦方向の判定)
    画面内に収まっているならTrue, 画面外ならFalse
    """
    yoko, tate = True, True
    if rct.left < 0 or WIDTH < rct.right: # 横方向のはみだすか
        yoko = False
    if rct.top < 0 or HEIGHT < rct.bottom: # 縦方向にはみだすか
        tate = False
    return yoko, tate

def gameover(screen: pg.Surface) -> None:
    """
    引数: screen Surface
    戻り値: None
    黒背景にコウカトンとGame Overを表示する。5s待つ。
    """
    fonto = pg.font.SysFont("arial", 30)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect()
    txt_rct.center = (WIDTH // 2, HEIGHT // 2)

    sad_kk_img = pg.transform.rotozoom(pg.image.load("fig/8.png"), 0, 0.9)
    # 左右配置用のこうかとんを生成
    left_rct = sad_kk_img.get_rect()
    left_rct.center = (txt_rct.left - 80, HEIGHT // 2)
    right_rct = sad_kk_img.get_rect()
    right_rct.center = (txt_rct.right + 80, HEIGHT // 2)

    black_bg = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(black_bg, (0,0,0), pg.Rect(0,0,WIDTH,HEIGHT))
    # 背景を少し透過させる
    black_bg.set_alpha(200)
    black_bg.blit(txt, txt_rct)
    black_bg.blit(sad_kk_img, left_rct)
    black_bg.blit(sad_kk_img, right_rct)

    screen.blit(black_bg, [0, 0])
    # 画面の更新
    pg.display.update()
    time.sleep(5)

def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    引数: None
    戻り値: 爆弾surfaceのリストとそれぞれの状態の爆弾の加速度のリストが要素なタプル
    爆弾の状態を生成する。
    """
    bb_imgs = []
    bb_accs = [a for a in range(1, 11)]
    for r in range(1, 11):
        bb_img = pg.Surface((20*r, 20*r))
        pg.draw.circle(bb_img, (255, 0, 0), (10*r, 10*r), 10*r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)

    return (bb_imgs, bb_accs)

def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    引数: None
    戻り値: 移動量タプルをキー、回転済みこうかとんSurfaceを値とする辞書
    """
    kk_img = pg.image.load("fig/3.png")        # 左向きの元画像
    kk_flip = pg.transform.flip(kk_img, True, False)  # 右向き

    kk_dict = {
        (0, 0):    pg.transform.rotozoom(kk_img, 0, 0.9),
        (-5, 0):   pg.transform.rotozoom(kk_img, 0, 0.9),     # 左
        (-5, 5):   pg.transform.rotozoom(kk_img, 45, 0.9),    # 左下
        (0, 5):    pg.transform.rotozoom(kk_flip, -90, 0.9),   # 下
        (5, 5):    pg.transform.rotozoom(kk_flip, -45, 0.9),   # 右下
        (5, 0):    pg.transform.rotozoom(kk_flip, 0, 0.9),    # 右
        (5, -5):   pg.transform.rotozoom(kk_flip, 45, 0.9),  # 右上
        (0, -5):   pg.transform.rotozoom(kk_flip, 90, 0.9),  # 上
        (-5, -5):  pg.transform.rotozoom(kk_img, -45, 0.9),   # 左上
    }
    return kk_dict

def calc_orientation(org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]) -> tuple[float, float]:
    """
    引数: org 爆弾Rect, dst こうかとんRect, current_xy 現在の移動方向ベクトル
    戻り値: 爆弾が移動すべき方向ベクトル (vx, vy) のタプル
    爆弾からこうかとんへの差ベクトルを、ノルムが√50になるよう正規化して返す。距離が300未満のときは慣性として current_xy をそのまま返す。
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    norm = math.hypot(dx, dy)
    if norm < 300:
        return current_xy
    return dx / norm * math.sqrt(50), dy / norm * math.sqrt(50)

def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    # kk_img = pg.transform.rotozoom(pg.image.load("fig/3.png"), 0, 0.9)
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0,0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200
    bb_imgs, bb_accs = init_bb_imgs()
    # bb_img = pg.Surface((20, 20)) # 空のSurface
    bb_img = bb_imgs[0]
    # pg.draw.circle(bb_img, (255, 0, 0), (10, 10), 10) # 半径10の赤い円
    # bb_img.set_colorkey((0, 0, 0)) # 余白を黒い部分を透過する
    bb_rct = bb_img.get_rect() # 爆弾rectを取得
    bb_rct.centerx = random.randint(0, WIDTH) # 爆弾の初期位置x
    bb_rct.centery = random.randint(0, HEIGHT) # 爆弾の初期位置y
    vx, vy = 5, 5 # 爆弾の移動速度
    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return

        if kk_rct.colliderect(bb_rct): # こうかとんと爆弾がぶつかっているか
            gameover(screen)
            print("ゲームオーバー")
            return # ゲームオーバー
        
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        # if key_lst[pg.K_UP]:
        #     sum_mv[1] -= 5
        # if key_lst[pg.K_DOWN]:
        #     sum_mv[1] += 5
        # if key_lst[pg.K_LEFT]:
        #     sum_mv[0] -= 5
        # if key_lst[pg.K_RIGHT]:
        #     sum_mv[0] += 5
        # 上の冗長なif文をfor文に直す
        for key, mv in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += mv[0] # 横方向
                sum_mv[1] += mv[1] # 縦方向
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            # 更新前の位置に戻す
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        kk_img = kk_imgs[tuple(sum_mv)]
        screen.blit(kk_img, kk_rct)
        vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
        avx = vx * bb_accs[min(tmr // 500, 9)]
        avy = vy * bb_accs[min(tmr // 500, 9)]
        if bb_img is not bb_imgs[min(tmr // 500, 9)]:
            bb_img = bb_imgs[min(tmr // 500, 9)]
            center = bb_rct.center
            bb_rct = bb_img.get_rect()
            bb_rct.center = center
            bb_rct.width = bb_img.get_rect().width
            bb_rct.height = bb_img.get_rect().height
        bb_rct.move_ip(avx, avy) # 爆弾の移動
        yoko, tate = check_bound(bb_rct)
        if not yoko: # 横方向　はみだすと符号反転
            # vx = -vx
            vx *= -1
        if not tate: # 縦方向
            # vy = -vy
            vy *= -1
        screen.blit(bb_img, bb_rct) # 爆弾の描画
        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()
