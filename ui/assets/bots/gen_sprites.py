#!/usr/bin/env python3
"""Author the 32x32 bot sprites with a tiny drawing kit, auto-outline them, and emit sprites.ts + a preview PNG."""
import re, struct, sys, zlib
from pathlib import Path

PALETTE = {
    'k': '#1b1628',  # ink
    'w': '#f4e5cb',  # parchment and chrome highlights
    'g': '#8c91a3',  # steel
    'G': '#55516d',
    'r': '#c86161',  # coral
    'R': '#773b50',
    'o': '#d38d59',  # copper
    'y': '#efbe72',  # gold
    'l': '#77a47e',  # sage
    'L': '#42645d',
    'c': '#8cd9d2',  # phosphor
    'C': '#3f8d9a',
    'b': '#647fba',  # cobalt
    'B': '#364668',
    'p': '#a086c6',  # lilac
    'P': '#564175',
    'm': '#da85aa',  # rose
    'n': '#704655',  # leather
    's': '#ebb194',  # skin
    'S': '#b77360',
    'd': '#8f5661',
}

SHADOW = {
    'w': 'g', 'g': 'G', 'r': 'R', 'o': 'n', 'l': 'L', 'c': 'C', 'b': 'B',
    'p': 'P', 'n': 'k', 'k': 'k',
}

class G:
    def __init__(s): s.g = [['.'] * 32 for _ in range(32)]
    def px(s, x, y, c):
        if 0 <= x < 32 and 0 <= y < 32: s.g[y][x] = c
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.px(x, y, c)
    def stamp(s, x, y, art):
        for j, row in enumerate(art):
            for i, ch in enumerate(row):
                if ch not in '. ': s.px(x + i, y + j, ch)
    def outline(s):
        src = [r[:] for r in s.g]
        for y in range(32):
            for x in range(32):
                if src[y][x] != '.': continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 32 and 0 <= ny < 32 and src[ny][nx] != '.':
                        s.g[y][x] = 'k'; break
    def rows(s): return [''.join(r) for r in s.g]

def body(g, top, pants, arms=None, skin='s', shoe='k'):
    arms = arms or top
    g.rect(14, 14, 17, 14, skin)
    g.rect(11, 15, 20, 24, top)
    shade = SHADOW[top]
    g.rect(19, 16, 20, 24, shade)
    g.rect(11, 24, 18, 24, shade)
    g.rect(8, 15, 9, 22, arms); g.rect(22, 15, 23, 22, arms)
    g.rect(8, 21, 9, 22, SHADOW[arms]); g.rect(22, 21, 23, 22, SHADOW[arms])
    g.rect(10, 16, 10, 23, 'k'); g.rect(21, 16, 21, 23, 'k')
    g.rect(12, 25, 14, 29, pants); g.rect(17, 25, 19, 29, pants)
    g.rect(14, 25, 14, 28, SHADOW[pants]); g.rect(19, 25, 19, 28, SHADOW[pants])
    g.rect(11, 29, 14, 30, shoe); g.rect(17, 29, 20, 30, shoe)
    g.px(11, 29, 'G'); g.px(18, 29, 'G')

def head(g, skin='s'):
    g.rect(11, 5, 20, 13, skin)
    g.rect(10, 8, 10, 10, skin); g.rect(21, 8, 21, 10, skin)  # ears
    shade = 'S' if skin == 's' else 'd'
    g.stamp(11, 9, ['.........' + shade, '.........' + shade, '........' + shade * 2,
                    '.' + shade + '......' + shade * 2, '..' + shade * 8])
    for x in (13, 18): g.px(x, 8, 'k'); g.px(x, 9, 'k')
    g.px(15, 11, 'S' if skin == 's' else 'k'); g.px(16, 11, 'S' if skin == 's' else 'k')

def hands(g, skin='s'):  # drawn last so props look gripped
    g.rect(8, 23, 9, 24, skin); g.rect(22, 23, 23, 24, skin)

def hair(g, c):
    g.rect(11, 4, 20, 6, c); g.rect(11, 7, 12, 9, c); g.rect(19, 7, 20, 9, c)

# ── characters ────────────────────────────────────────────────────────────────

def research():
    g = G(); body(g, 'o', 'n', arms='w', shoe='n'); head(g)
    g.rect(14, 15, 17, 17, 'w'); g.px(15, 19, 'k'); g.px(15, 21, 'k'); g.px(16, 19, 'k'); g.px(16, 21, 'k')
    g.rect(11, 7, 11, 8, 'n'); g.rect(20, 7, 20, 8, 'n')                 # sideburns
    g.rect(12, 1, 19, 4, 'n'); g.px(15, 1, 'k'); g.px(16, 1, 'k'); g.rect(12, 4, 19, 4, 'o'); g.rect(9, 5, 22, 6, 'n')  # fedora
    g.stamp(25, 12, ["..yyy..", ".yccwy.", "ycccccy", "ycccccy", "ycccccy", ".ycccy.", "..yyy.."])  # magnifier
    for p in ((26, 19), (25, 20), (24, 21), (23, 22)): g.px(*p, 'n')
    g.rect(0, 18, 7, 24, 'w'); g.rect(1, 20, 6, 20, 'g'); g.rect(1, 22, 6, 22, 'g'); g.rect(0, 24, 7, 24, 'g'); g.px(5, 18, 'r'); g.px(6, 18, 'r')  # stack of filings
    g.stamp(12, 2, ['ooooyy..', 'oo......'])
    g.stamp(9, 5, ['yyyyyooooooooo', '...........nnn'])
    g.stamp(11, 15, ['yy......nn', 'y.......nn', '.o.....nn.', '..y...nn..', '..y..n....', '..o..n....'])
    g.stamp(25, 12, ['..yyy..', '.ywCyy.', 'ywCCCyo', 'yCCcCyo', 'oCcCCon', '.oyyon.', '..onn..'])
    g.stamp(1, 18, ['wy....', '.gggg.', 'wwwwwg', 'ggggg.', 'wwwwwg', '.gggg.', 'ooooyy'])
    hands(g); g.outline(); return g

def news():
    g = G(); body(g, 'c', 'b'); head(g); hair(g, 'y')
    g.rect(12, 19, 14, 19, 'w'); g.rect(12, 21, 14, 21, 'w'); g.rect(17, 17, 19, 18, 'w')
    g.rect(12, 2, 19, 3, 'g'); g.rect(11, 4, 11, 8, 'g'); g.rect(20, 4, 20, 8, 'g')   # headphone band
    g.rect(8, 6, 10, 11, 'r'); g.rect(21, 6, 23, 11, 'r')               # big cups
    g.rect(2, 17, 7, 24, 'g'); g.rect(3, 19, 6, 21, 'k')                 # handheld radio
    for p in ((3, 19), (5, 19), (4, 20), (6, 20), (3, 21), (5, 21)): g.px(*p, 'g')
    g.px(3, 23, 'y'); g.px(5, 23, 'r')
    g.rect(3, 3, 3, 16, 'g'); g.px(3, 2, 'r'); g.px(3, 6, 'w'); g.px(3, 10, 'w')  # antenna
    g.rect(24, 21, 27, 24, 'w'); g.rect(25, 22, 26, 23, 'g')             # tape roll
    for y, x in ((25, 25), (26, 25), (27, 26), (28, 26), (29, 25), (30, 25)): g.rect(x, y, x + 1, y, 'w')
    for p in ((26, 26), (27, 28), (25, 30)): g.px(*p, 'g')
    g.px(26, 25, 'r')
    g.stamp(8, 6, ['oyr..........roR', 'ryR..........RrR', 'ryR..........RrR', 'rRR..........RRR'])
    g.stamp(12, 4, ['yyyoonoo', 'yyoonnon', 'yoonn...'])
    g.stamp(12, 15, ['w.....CC', 'cc...CC.', '........', '....yr..', '....ro..', '....CC..'])
    g.stamp(2, 17, ['wgggGg', 'gCCCCG', 'gCccCG', 'GkCkkG', 'GkkCkG', 'GkCkkG', 'GoGyRG', 'GGkGGG'])
    g.stamp(21, 10, ['R...', 'Gkk.', '..kR', '...o'])
    hands(g); g.outline(); return g

def insider():
    g = G(); body(g, 'p', 'k'); head(g)
    g.rect(11, 25, 20, 27, 'p'); g.rect(10, 25, 10, 27, 'p'); g.rect(21, 25, 21, 27, 'p')   # long trench
    g.rect(15, 21, 15, 27, 'k'); g.rect(11, 20, 20, 20, 'n'); g.rect(15, 20, 16, 20, 'y')
    g.px(14, 22, 'y'); g.px(14, 24, 'y')
    g.rect(12, 13, 13, 15, 'p'); g.rect(18, 13, 19, 15, 'p'); g.rect(12, 16, 13, 16, 'k'); g.rect(18, 16, 19, 16, 'k')  # collar up
    g.rect(12, 28, 14, 28, 'k'); g.rect(17, 28, 19, 28, 'k')
    g.rect(12, 8, 14, 9, 'k'); g.rect(17, 8, 19, 9, 'k'); g.rect(15, 8, 16, 8, 'k'); g.px(13, 8, 'c'); g.px(18, 8, 'c')  # shades
    g.rect(12, 1, 19, 4, 'k'); g.rect(12, 4, 19, 4, 'p'); g.px(13, 2, 'g'); g.rect(8, 5, 23, 6, 'k')   # fedora, low
    g.rect(23, 14, 31, 22, 'g'); g.rect(24, 15, 30, 21, 'k')              # on-chain scope
    g.stamp(24, 15, ["kkkkkkl", "kkkkkik".replace('i', 'l'), "kkkkikk".replace('i', 'l'), "kkklkkk", "kccckck", "ccccccK".replace('K', 'k'), "kccckkk"])
    g.rect(2, 19, 7, 24, 'n'); g.rect(2, 18, 4, 18, 'n'); g.rect(4, 21, 5, 22, 'w'); g.px(4, 22, 'r'); g.px(5, 22, 'r')  # dossier
    g.stamp(12, 2, ['pPPPP...', 'pPP.....', 'ppmpPPPP'])
    g.stamp(8, 5, ['PPppppppPPPPPPPP'])
    g.stamp(11, 15, ['pp......PP', '.pp....PP.', '..p...PP..', '..p..PP...', '..p..P....', '..........', '.........P', '........PP', '.......PPP'])
    g.stamp(23, 14, ['cggggggGG', 'gLLLLLlLG', 'gLLLLlLLG', 'gLLLlLLLG', 'gLLlLLLLG', 'gLlLLcLCG', 'gccccccCG', 'gLcccLLCG', 'GGGGGGGGG'])
    g.stamp(12, 8, ['kcc..kcC', 'kCk..kCk'])
    hands(g); g.outline(); return g

def screener():
    g = G(); body(g, 'r', 'b', shoe='n'); head(g)
    g.rect(12, 18, 19, 24, 'b'); g.rect(12, 15, 13, 17, 'b'); g.rect(18, 15, 19, 17, 'b'); g.px(12, 18, 'y'); g.px(19, 18, 'y')  # overalls
    g.rect(13, 10, 18, 10, 'w'); g.rect(12, 12, 19, 13, 'w'); g.rect(11, 11, 11, 13, 'w'); g.rect(20, 11, 20, 13, 'w'); g.px(15, 11, 'S'); g.px(16, 11, 'S')  # grey beard
    g.rect(12, 2, 19, 3, 'y'); g.rect(12, 4, 19, 4, 'n'); g.rect(8, 5, 23, 6, 'y')   # straw hat
    g.px(10, 5, 'n'); g.px(21, 5, 'n')
    g.rect(1, 12, 10, 12, 'g'); g.px(1, 13, 'g'); g.px(10, 13, 'g'); g.rect(6, 13, 7, 24, 'n')  # pickaxe
    g.stamp(23, 20, ["..y.yy...", ".yy.yyy..", "ggggggggg", "gkgkgkgkg", ".ggggggg."])  # sieve with gold
    for p in ((24, 26), (27, 28), (25, 30)): g.px(*p, 'y')
    g.stamp(12, 2, ['wyyyyyoo', 'yyooooyy'])
    g.stamp(8, 5, ['owyyyyyyyyyyyyoo', 'nnnoooooooooonnn'])
    g.stamp(12, 18, ['y......y', 'bCCCCb.B', 'bCbbCb.B', 'bCCCCb.B', 'bbbbbb.B'])
    g.stamp(2, 12, ['wggggggGG', 'g......G.'])
    g.stamp(23, 20, ['..y.yy...', '.oyyoyo..', 'wgggggggG', 'gCkCkCkCG', '.GGGGGGG.'])
    hands(g); g.outline(); return g

def backtest():
    g = G(); body(g, 'w', 'g'); head(g)
    g.rect(10, 2, 21, 6, 'w'); g.rect(9, 4, 10, 8, 'w'); g.rect(21, 4, 22, 8, 'w')   # wild hair
    for x in (11, 14, 17, 20): g.px(x, 1, 'w')
    for x in (13, 16, 19): g.px(x, 3, 'g')
    g.rect(11, 7, 14, 10, 'k'); g.rect(12, 8, 13, 9, 'c'); g.rect(17, 7, 20, 10, 'k'); g.rect(18, 8, 19, 9, 'c')
    g.rect(15, 8, 16, 8, 'k'); g.px(13, 9, 'k'); g.px(18, 9, 'k')        # goggles
    g.rect(11, 25, 20, 26, 'w'); g.rect(15, 16, 16, 26, 'l'); g.rect(14, 16, 14, 26, 'g'); g.rect(17, 16, 17, 26, 'g')  # lab coat over a green shirt
    g.rect(12, 27, 14, 29, 'g'); g.rect(17, 27, 19, 29, 'g')
    g.rect(12, 20, 13, 21, 'g'); g.px(13, 19, 'r')
    g.stamp(3, 15, ["nnnnnn", "cyyyyc", ".cyyc.", "..cc..", "..yy..", ".cwwc.", "cwyywc", "cyyyyc", "nnnnnn"])  # hourglass
    g.stamp(24, 15, ["..ccc..", "...w...", "...w...", "..www..", ".wwlww.", "wwlllww", "wlllllw", "wlllllw", ".wwwww."])  # flask
    for p in ((27, 13), (26, 11), (28, 10)): g.px(*p, 'l')
    g.stamp(10, 3, ['.wwwww.wggg.', 'ww.ww.wwgggg', '.ww.ww...ggg', '.....ww.ww.g'])
    g.stamp(12, 8, ['wc....wc', 'cC....cC'])
    g.stamp(11, 15, ['wgg....Ggg', 'w.w....G..', '..w....G..', '..ww..Gg..', '......Gg..'])
    g.stamp(3, 15, ['yooooo', 'c.yycC', '.cyyC.', '..cC..', '..yC..', '.cwwC.', 'cwyoyC', 'coyyyC', 'ooonnn'])
    g.stamp(24, 15, ['..wcc..', '...w...', '...C...', '..wcC..', '.wclcC.', 'wcllllC', 'clwcLLC', 'cLLLLLC', '.cCCCC.'])
    hands(g); g.outline(); return g

def trade_planner():
    g = G(); body(g, 'b', 'g'); head(g)
    g.rect(14, 15, 17, 16, 'w'); g.rect(15, 17, 16, 17, 'r')
    for x in (13, 18):
        for y in (18, 20, 22): g.px(x, y, 'y')
    g.rect(11, 15, 12, 15, 'y'); g.rect(19, 15, 20, 15, 'y')             # epaulettes
    g.rect(11, 7, 11, 8, 'n'); g.rect(20, 7, 20, 8, 'n')
    g.rect(12, 2, 19, 4, 'b'); g.rect(12, 4, 19, 4, 'k'); g.rect(15, 3, 16, 3, 'y'); g.rect(11, 5, 20, 6, 'k')  # captain's cap
    g.stamp(24, 17, ["..yyy..", ".ywwwy.", "ywwrwwy", "ywwkwwy", "ywwbwwy", ".ywwwy.", "..yyy.."])  # compass
    g.rect(0, 15, 7, 24, 'w'); g.rect(1, 16, 6, 23, 'b')                  # blueprint
    g.rect(1, 18, 6, 18, 'l'); g.rect(1, 20, 6, 20, 'w'); g.rect(1, 22, 6, 22, 'r')
    g.stamp(12, 2, ['cbbbbbbB', 'bbbwybBB', 'BBBBBBBB'])
    g.stamp(11, 5, ['gBBBBBBBBG'])
    g.stamp(11, 15, ['wy......yo', 'bBw....wBB', '.cB....BB.', '.y.....oB.', '...c...BB.', '.y.....oB.'])
    g.stamp(0, 15, ['wwgggggg', 'wCbBBBbg', 'wbcBBBbg', 'wlclllbg', 'wbbbCbBg', 'wcccccBg', 'wbbbCbBg', 'wRRRRRBg', 'wBbBBBbg', 'gggggggg'])
    g.stamp(24, 17, ['..wyy..', '.ywggy.', 'ywgRggo', 'ywwywgo', 'oywBwgn', '.oyggo.', '..onn..'])
    hands(g); g.outline(); return g

def portfolio():
    g = G(); body(g, 'r', 'g', arms='w', skin='S'); head(g, 'S')
    g.rect(10, 6, 11, 9, 'w'); g.rect(20, 6, 21, 9, 'w'); g.rect(13, 5, 18, 5, 'w')   # white hair at the sides
    g.rect(12, 7, 14, 9, 'y'); g.rect(17, 7, 19, 9, 'y'); g.rect(13, 8, 13, 8, 'S'); g.rect(18, 8, 18, 8, 'S')
    g.rect(13, 8, 13, 9, 'S'); g.rect(18, 8, 18, 9, 'S'); g.px(13, 8, 'k'); g.px(18, 8, 'k'); g.rect(15, 8, 16, 8, 'y')   # round specs
    g.rect(14, 15, 17, 18, 'w'); g.rect(14, 15, 17, 15, 'k'); g.rect(15, 15, 16, 16, 'r')   # shirt + bow tie
    g.px(15, 20, 'y'); g.px(15, 22, 'y')
    g.rect(0, 15, 7, 24, 'n'); g.rect(1, 24, 7, 24, 'w'); g.rect(2, 18, 5, 21, 'y'); g.rect(3, 19, 4, 20, 'n')  # ledger
    g.stamp(22, 14, ["gggggggg", "grrrrrrg", "grryyrrg", "gryyyyrg", "grryyrrg", "grrrrrrg", ".grrrrg.", ".grrrrg.", "..grrg..", "..grrg..", "...gg..."])  # shield
    g.stamp(10, 6, ['ww........gg', 'wg........gg', 'wg........gG'])
    g.stamp(12, 7, ['wyok.yyo', 'ykyyykyo', 'oyy..oyo'])
    g.stamp(11, 15, ['rwwRRwwRRR', 'oRworw.RRR', '..w..w..R.', '...ww...R.', 'o.......R.', 'o.......R.'])
    g.stamp(0, 15, ['oyoooonn', 'onnnnnkn', 'onnnnnkn', 'onwyyokn', 'onyRnokn', 'onoyyokn', 'onnnnnkn', 'onnnnnkn', 'ooonnnkn', 'gwwggggn'])
    g.stamp(24, 15, ['wyyyyG', 'yrRRoG', 'yryRoG', 'yryyoG', 'yRRRoG', 'yRRRoG', 'oyRRo.', '.yoo..', '..o...'])
    hands(g, 'S'); g.outline(); return g

def strategy_lab():
    g = G(); body(g, 'l', 'l', shoe='n'); head(g)
    g.rect(11, 25, 20, 28, 'l'); g.rect(10, 26, 21, 28, 'l'); g.rect(11, 29, 20, 29, 'l')
    g.rect(11, 21, 20, 21, 'y')                                           # rope belt
    g.rect(13, 10, 18, 10, 'w'); g.rect(12, 11, 19, 12, 'w'); g.rect(13, 13, 18, 16, 'w'); g.rect(14, 17, 17, 18, 'w')  # long beard
    g.px(1 + 0, 0, '.')
    for y, (x0, x1) in enumerate([(15, 16), (14, 17), (13, 18), (12, 19)], start=1): g.rect(x0, y, x1, y, 'p')  # wizard hat cone
    g.rect(12, 4, 19, 4, 'y'); g.rect(9, 5, 22, 6, 'p'); g.px(15, 2, 'y'); g.px(14, 3, 'y'); g.px(17, 3, 'y')
    g.stamp(3, 16, ["..nn..", "..ww..", "..ww..", ".wwww.", "wwmmww", "wmmmmw", "wmmmmw", "wwwwww"])  # pink potion
    g.stamp(24, 16, [".nn.", ".ww.", "wccw", "wccw", "wccw", "wccw", "wccw", ".ww."])               # cyan vial
    for p in ((26, 12), (28, 10), (25, 8)): g.px(*p, 'c')
    for p in ((6, 12), (4, 10)): g.px(*p, 'm')
    g.px(27, 14, 'y'); g.px(3, 13, 'y')
    g.stamp(13, 1, ['..mpp.', '.mpyPP', 'mpprPP'])
    g.stamp(9, 5, ['ppmmppppPPPPPP', 'PPpPPPppPPPPPP'])
    g.stamp(12, 12, ['wggwwwgg', '.wgwwgg.', '.wgwggg.', '.wgwwgg.', '..wggg..', '..wggg..', '..wggg..'])
    g.stamp(11, 20, ['l........L', 'wyyyyyyyoo', 'l..y.....L', 'l..o.....L', 'l.......LL', 'l......LLL', 'l......LLL', 'l.....LLLL', 'LLL...LLLL', 'LLLLLLLLLL'])
    g.stamp(3, 16, ['..on..', '..wg..', '..wg..', '.wwgg.', 'wwmmgG', 'wmwmRG', 'wmRRRG', 'gGGGGG'])
    g.stamp(24, 16, ['.on.', '.wg.', 'wccG', 'wwCG', 'wcCG', 'wCCG', 'gCCG', '.GG.'])
    hands(g); g.outline(); return g

def average_down():
    # Surveyor with a brass level and a stepped price board.
    g = G(); body(g, 'l', 'b', arms='g', skin='S', shoe='n'); head(g, 'S')
    g.stamp(9, 1, ["....wwwyoo....", "..wyooooooon..", ".wyyoyooyonnn.", ".oyooyooyonnn.",
                   "wyyoooooonnnnn", "nnnnnnnnnnnnnn"])
    g.stamp(11, 15, ["wll....LLw", "lyL....Lyl", "lyL....Lyl", "lyyyyyyyyl", "llllllLLLL",
                    "ll..ww.LLL", "ll..gg.LLL", "llllllllLL"])
    g.stamp(1, 15, ["ooooooy", "nBBBBBy", "nbccBBy", "nBbcBBy", "nBBccBy",
                   "nBBBcky", "nBBBBcy", "ooyyyyy"])
    g.stamp(24, 19, ["..wwy..", ".wylyo.", "wylclon", "oyycynn", ".oonnn.", "..onn.."])
    hands(g, 'S'); g.outline(); return g

def pump_review():
    # Signal technician with a spike readout and a high-visibility visor.
    g = G(); body(g, 'r', 'g', arms='b', skin='d'); head(g, 'S')
    g.stamp(10, 2, ["..mmrRRRRP..", ".mrrRRRRRPP.", "mrrRRRRPPPPP", "rrrRPPPPPPPP",
                    "wcccccccCCCG", "wcCCCCCcCCCG", "CCCCCCCCGGGG"])
    g.stamp(10, 10, ["g..........G", "G..........G", ".G........G."])
    g.stamp(11, 15, ["mmw....RRo", "mrrr..RRRR", "m.yy..gRRR", "r.yy..gRRR",
                    "r..rrrrRRR", "RRRRRRRRRR", "wwoooooooo", "RRRRRRRRRR"])
    g.stamp(1, 17, ["wgggggg", "gBBBBBG", "gBBBcBG", "gBBcCcG", "gBccBCG",
                    "gccBBBG", "GGBgGGG", "GGGGGGG"])
    g.stamp(24, 19, [".CC.", "cooC", "cyoC", "cyoC", "cCCG", ".GG."])
    hands(g, 'S'); g.outline(); return g

def generic():
    g = G(); body(g, 'g', 'k'); head(g); hair(g, 'n'); hands(g); g.outline(); return g

SPRITES = {
    'research': research, 'news': news, 'insider': insider, 'screener': screener,
    'backtest': backtest, 'trade-planner': trade_planner, 'portfolio': portfolio, 'strategy-lab': strategy_lab,
    'average-down': average_down, 'pump-review': pump_review, '_generic': generic,
}

def png(w, h, rgba):
    raw = b''.join(b'\x00' + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    def chunk(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw)) + chunk(b'IEND', b'')

def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def preview(out, names, scale=8, cols=3):
    rows_n = (len(names) + cols - 1) // cols; cw = 32 * scale + 8
    W, H = cols * cw, rows_n * cw
    buf = bytearray(W * H * 4)
    for i in range(0, len(buf), 4): buf[i:i + 4] = bytes((38, 20, 70, 255))
    for n, name in enumerate(names):
        ox, oy = (n % cols) * cw + 4, (n // cols) * cw + 4
        for y, row in enumerate(SPRITES[name]().rows()):
            for x, ch in enumerate(row):
                if ch == '.': continue
                r, gg, b = hexrgb(PALETTE[ch])
                for dy in range(scale):
                    for dx in range(scale):
                        o = ((oy + y * scale + dy) * W + ox + x * scale + dx) * 4
                        buf[o:o + 4] = bytes((r, gg, b, 255))
    Path(out).write_bytes(png(W, H, buf))

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'preview':
        names = sys.argv[3:] or [k for k in SPRITES if k != '_generic']
        preview(sys.argv[2], names)
    else:  # ts
        out = ["// Pixel-art bot sprites: 32x32 grids, with '.' for transparent pixels.",
               "// Generated by ui/assets/bots/gen_sprites.py.", "",
               "export const PALETTE: Record<string, string> = {"]
        for k, v in PALETTE.items(): out.append(f"  {k}: '{v}',")
        out += ["}", "", "export const SPRITES: Record<string, string[]> = {"]
        # sprites drawn straight into the target file (lemma, world) have no function here: keep them
        old = Path(sys.argv[2]).read_text() if Path(sys.argv[2]).exists() else ''
        kept = {n: re.findall(r"'([^']{32})'", g) for n, g in re.findall(r"  '(\w+)': \[\n(.*?)\n  \],", old, re.S)}
        drawn = {n: fn().rows() for n, fn in SPRITES.items()}
        for name, rows in {**drawn, **{n: g for n, g in kept.items() if n not in drawn}}.items():
            assert len(rows) == 32 and all(len(row) == 32 for row in rows), name
            assert all(ch == '.' or ch in PALETTE for row in rows for ch in row), name
            out.append(f"  '{name}': [")
            out += [f"    '{r}'," for r in rows]
            out.append("  ],")
        out.append("}")
        Path(sys.argv[2]).write_text('\n'.join(out) + '\n')
