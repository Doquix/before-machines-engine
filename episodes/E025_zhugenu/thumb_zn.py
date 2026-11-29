"""E025 thumbnail in the mystery format (engine thumbs.py): the repeating crossbow alone, one phrase."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.abspath(os.path.join(HERE, '..', '..')), HERE]
import lib; lib.BLEND = True
import zn, mesh3d as M, world25 as W25, thumbs
FLAT = W25.Cam3(0, 0, -3600, 0, F=3600, horizon=0, cx=0)
def item(pn):
    m = zn.zhugenu_mesh(1.0, True, True, 9)
    M.draw_mesh(pn, FLAT, m, (560, 1300, 0), M.rot(-0.75, -0.45, 0), scale=6.0)
thumbs.mystery(item, 'dusk', None, ("MING CHINA'S", 'RIFLE?'), sizes=(130, 150), colors=(thumbs.GOLD, thumbs.GOLD),
               reticle=240, out=os.path.join(HERE, 'E025'))
