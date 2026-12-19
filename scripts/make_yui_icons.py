# Modified by OpenYui contributors, December 2026.
"""Generate original OpenYui companion icons and tray animation assets."""
from pathlib import Path
import math
from PIL import Image, ImageDraw

BASE=Path(__file__).resolve().parents[1]
def frame(state="idle", phase=0, size=512, tile=False):
    im=Image.new("RGBA",(512,512)); d=ImageDraw.Draw(im)
    if tile:
        d.rounded_rectangle((24,24,488,488),radius=110,fill="#f7cfdf",outline="#eab2ce",width=4)
    dy=round(4*math.sin(phase*math.tau)) if state=="thinking" else 0
    d.ellipse((80,80+dy,432,432+dy),fill="#ffe4f2",outline="#e8a9cd",width=4)
    d.ellipse((135,111+dy,223,236+dy),fill="#f5bdd8",outline="#e5a0c4",width=3)
    d.ellipse((287,111+dy,375,236+dy),fill="#f5bdd8",outline="#e5a0c4",width=3)
    d.rounded_rectangle((132,179+dy,380,377+dy),radius=102,fill="#fff9fc",outline="#f0cadd",width=3)
    h=20 if state=="hearing" else 26
    for x in (216,296):
        d.ellipse((x-9,248-h//2+dy,x+9,248+h//2+dy),fill="#683650")
    for x in (174,338):
        d.ellipse((x-15,286+dy,x+15,298+dy),fill="#efa6c7")
    if state=="speaking":
        h=10+round(10*abs(math.sin(phase*math.tau)))
        d.ellipse((245,282+dy,267,282+h+dy),fill="#bd799b")
    elif state=="error":
        d.arc((244,295+dy,268,311+dy),180,360,fill="#a95985",width=4)
    else:
        d.arc((244,274+dy,268,296+dy),0,180,fill="#935477",width=4)
    d.polygon([(404,118+dy),(409,134+dy),(424,139+dy),(409,144+dy),(404,160+dy),(399,144+dy),(384,139+dy),(399,134+dy)],fill="#c76a9e")
    return im.resize((size,size),Image.Resampling.LANCZOS)
def main():
    public=BASE/"frontend/public"
    for name,size in [("apple-touch-icon.png",180),("pwa-192x192.png",192),("pwa-512x512.png",512)]:
        frame(size=size,tile=True).save(public/name)
    frame(tile=True).save(public/"favicon.ico",sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    tauri=BASE/"frontend/src-tauri/icons"
    for name,size in [("32x32.png",32),("128x128.png",128),("128x128@2x.png",256),("256x256.png",256),("icon.png",512)]:
        frame(size=size,tile=True).save(tauri/name)
    frame(tile=True).save(tauri/"icon.ico",sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    for state in ("idle","hearing","speaking","thinking","error"):
        frames=[frame(state,i/12,size=192) for i in range(12)]
        frames[0].save(BASE/"src/ultron/widget_orb"/(state+".webp"),format="WEBP",save_all=True,append_images=frames[1:],duration=85,loop=0,lossless=True)
    frame(size=512,tile=True).save(BASE/"assets/yui-logo.png")
if __name__=="__main__":main()
