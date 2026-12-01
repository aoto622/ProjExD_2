import math
import os
import random
import sys
import time
import pygame as pg


WIDTH, HEIGHT = 1100, 650
DELTA = {
    pg.K_UP: (0, -5),
    pg.K_DOWN: (0, +5),
    pg.K_LEFT: (-5, 0),
    pg.K_RIGHT: (+5, 0),
}
MAX_BOMBS = 64  # フリーズ防止用の最大爆弾数
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def check_bound(obj_rct: pg.Rect) -> tuple[bool, bool]:
    """
    引数: こうかとんRectかばくだんRect
    戻り値: タプル(横方向判定結果, 縦方向判定結果)
    画面内ならTrue, 画面外ならFalse
    """
    yoko, tate = True, True
    if obj_rct.left < 0 or WIDTH < obj_rct.right:
        yoko = False
    if obj_rct.top < 0 or HEIGHT < obj_rct.bottom:
        tate = False
    return yoko, tate


def gameover(screen: pg.Surface) -> None:
    """
    ゲームオーバー時に半透明の黒い画面に「Game Over」と泣いているこうかとんを5秒間表示する
    引数: 画面Surface
    """
    bo_img = pg.Surface((WIDTH, HEIGHT))
    pg.draw.rect(bo_img, (0, 0, 0), pg.Rect(0, 0, WIDTH, HEIGHT))
    bo_img.set_alpha(200)
    fonto = pg.font.Font(None, 80)
    txt = fonto.render("Game Over", True, (255, 255, 255))
    txt_rct = txt.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    bo_img.blit(txt, txt_rct)
    kk_cry_img = pg.image.load("fig/8.png")
    bo_img.blit(kk_cry_img, [330, 290])
    bo_img.blit(kk_cry_img, [730, 290])
    screen.blit(bo_img, [0, 0])
    pg.display.update()
    time.sleep(5)


def init_bb_imgs() -> tuple[list[pg.Surface], list[int]]:
    """
    サイズの異なる爆弾Surfaceを要素としたリストと加速度リストを返す
    戻り値: タプル(爆弾Surfaceのリスト, 加速度のリスト)
    """
    bb_imgs = []
    for r in range(1, 11):
        bb_img = pg.Surface((20 * r, 20 * r))
        pg.draw.circle(bb_img, (255, 0, 0), (10 * r, 10 * r), 10 * r)
        bb_img.set_colorkey((0, 0, 0))
        bb_imgs.append(bb_img)
    bb_accs = [a for a in range(1, 11)]
    return bb_imgs, bb_accs


def get_kk_imgs() -> dict[tuple[int, int], pg.Surface]:
    """
    移動量の合計値タプルをキー，対応する画像Surfaceを値とした辞書を返す
    戻り値: 移動量タプルと回転・反転済みこうかとんSurfaceの辞書
    """
    kk_img_base = pg.image.load("fig/3.png")
    kk_img_flip = pg.transform.flip(kk_img_base, True, False)
    return {
        (0, 0): pg.transform.rotozoom(kk_img_base, 0, 0.9),
        (-5, 0): pg.transform.rotozoom(kk_img_base, 0, 0.9),
        (-5, -5): pg.transform.rotozoom(kk_img_base, -45, 0.9),
        (0, -5): pg.transform.rotozoom(kk_img_flip, 90, 0.9),
        (+5, -5): pg.transform.rotozoom(kk_img_flip, 45, 0.9),
        (+5, 0): pg.transform.rotozoom(kk_img_flip, 0, 0.9),
        (+5, +5): pg.transform.rotozoom(kk_img_flip, -45, 0.9),
        (0, +5): pg.transform.rotozoom(kk_img_flip, -90, 0.9),
        (-5, +5): pg.transform.rotozoom(kk_img_base, 45, 0.9),
    }


def calc_orientation(
    org: pg.Rect, dst: pg.Rect, current_xy: tuple[float, float]
) -> tuple[float, float]:
    """
    orgから見てdstがある方向を示す正規化済み方向ベクトルを返す
    引数1 org: 移動元Rect（爆弾）
    引数2 dst: 移動先Rect（こうかとん）
    引数3 current_xy: 現在の移動方向ベクトル
    戻り値: 計算後の移動方向ベクトル(vx, vy)
    """
    dx = dst.centerx - org.centerx
    dy = dst.centery - org.centery
    norm = math.hypot(dx, dy)
    if norm < 300:
        return current_xy
    vx = dx / norm * math.sqrt(50)
    vy = dy / norm * math.sqrt(50)
    return vx, vy


def double_bombs(bombs: list[list], base_img: pg.Surface) -> None:
    """
    現在の爆弾リストの要素数を倍に増やす（上限MAX_BOMBSまで）
    引数1 bombs: [爆弾Rect, vx, vy] を格納したリスト
    引数2 base_img: Rect生成用の爆弾Surface
    """
    add_count = min(len(bombs), MAX_BOMBS - len(bombs))
    for _ in range(add_count):
        new_rct = base_img.get_rect()
        new_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
        angle = random.uniform(0, 2 * math.pi)
        new_vx = math.cos(angle) * math.sqrt(50)
        new_vy = math.sin(angle) * math.sqrt(50)
        bombs.append([new_rct, new_vx, new_vy])


def main():
    pg.display.set_caption("逃げろ！こうかとん")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    bg_img = pg.image.load("fig/pg_bg.jpg")    
    kk_imgs = get_kk_imgs()
    kk_img = kk_imgs[(0, 0)]
    kk_rct = kk_img.get_rect()
    kk_rct.center = 300, 200

    bb_imgs, bb_accs = init_bb_imgs()
    first_rct = bb_imgs[0].get_rect()
    first_rct.center = random.randint(0, WIDTH), random.randint(0, HEIGHT)
    bombs = [[first_rct, +5.0, +5.0]]

    clock = pg.time.Clock()
    tmr = 0
    while True:
        for event in pg.event.get():
            if event.type == pg.QUIT: 
                return
        screen.blit(bg_img, [0, 0]) 

        key_lst = pg.key.get_pressed()
        sum_mv = [0, 0]
        for key, tpl in DELTA.items():
            if key_lst[key]:
                sum_mv[0] += tpl[0]
                sum_mv[1] += tpl[1]
        kk_rct.move_ip(sum_mv)
        if check_bound(kk_rct) != (True, True):
            kk_rct.move_ip(-sum_mv[0], -sum_mv[1])
        kk_img = kk_imgs[tuple(sum_mv)]
        screen.blit(kk_img, kk_rct)

        # 5秒（250フレーム）経過するごとに爆弾の数を倍にする
        if tmr > 0 and tmr % 250 == 0:
            double_bombs(bombs, bb_imgs[0])

        idx = min(tmr // 500, 9)
        bb_img = bb_imgs[idx]

        for bomb in bombs:
            bb_rct, vx, vy = bomb
            if kk_rct.colliderect(bb_rct):
                gameover(screen)
                return

            vx, vy = calc_orientation(bb_rct, kk_rct, (vx, vy))
            avx = vx * bb_accs[idx]
            avy = vy * bb_accs[idx]
            bb_rct.width = bb_img.get_rect().width
            bb_rct.height = bb_img.get_rect().height

            bb_rct.move_ip(avx, avy)
            yoko, tate = check_bound(bb_rct)
            if not yoko:
                vx *= -1
            if not tate:
                vy *= -1

            bomb[1], bomb[2] = vx, vy
            screen.blit(bb_img, bb_rct)

        pg.display.update()
        tmr += 1
        clock.tick(50)


if __name__ == "__main__":
    pg.init()
    main()
    pg.quit()
    sys.exit()