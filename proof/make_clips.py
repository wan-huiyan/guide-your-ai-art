"""Three made-up broken clips, each with a known mechanical cause.

    uv run --with pillow python3 proof/make_clips.py <outdir>

Writes case-1, case-2 and case-3, each with start.png, clip.mp4 and message.txt. Needs ffmpeg.
"""
import math,os,subprocess,sys
from PIL import Image,ImageDraw
O=sys.argv[1]; INK,CREAM=(40,36,32),(251,248,241)
def figure(w,h,arm,bg=CREAM,cx=None):
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); cx=cx or w//2
    d.ellipse([cx-90,90,cx+90,270],outline=INK,width=8,fill=(245,205,175))
    for x in(cx-36,cx+18): d.ellipse([x,165,x+18,190],fill=INK)
    d.arc([cx-34,195,cx+34,238],10,170,fill=INK,width=6)
    d.polygon([(cx-60,270),(cx+60,270),(cx+110,560),(cx-110,560)],fill=(120,150,205),outline=INK,width=8)
    d.line([(cx-55,330),(cx-190,430)],fill=INK,width=16)
    a=math.radians(arm); ex,ey=cx+55+170*math.cos(a),330-170*math.sin(a)
    d.line([(cx+55,330),(ex,ey)],fill=INK,width=16); d.ellipse([ex-26,ey-26,ex+26,ey+26],fill=(245,205,175),outline=INK,width=7)
    for x in(cx-58,cx+18): d.rectangle([x,560,x+40,640],fill=INK)
    return im
def save(name,start,frames,size,vf=None,fps=24):
    p=f'{O}/{name}'; os.makedirs(p,exist_ok=True); start.save(p+'/start.png')
    w,h=frames[0].size
    c=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-']+(['-vf',vf] if vf else [])+['-c:v','libx264','-crf','6','-pix_fmt','yuv444p',p+'/clip.mp4']
    subprocess.run(c,input=b''.join(f.tobytes() for f in frames),check=True)
# 1: wide start image, square output: the tool cropped the middle. The raised hand is lost from frame 0.
wide=lambda t: figure(1280,720,25+12*math.sin(t/5),cx=840)
save('case-1',wide(0),[wide(t) for t in range(48)],None,'crop=720:720:280:0,scale=640:640')
# 2: background right at frame 0, drifts by a few levels from frame 41 on.
def drift(t):
    k=0 if t<41 else min(6,(t-40)*0.5); return tuple(round(c-k*m) for c,m in zip(CREAM,(1,1.2,1.6)))
save('case-2',figure(720,720,20),[figure(720,720,20+35*math.sin(t/6),bg=drift(t)) for t in range(84)],None)
# 3: arm goes up at one constant speed (0-19), holds still (20-37), comes down at the same speed (38-57), nothing moves after (58-95).
def arm(t): return 20+3*t if t<20 else 80 if t<38 else 80-3*(t-38) if t<58 else 20
save('case-3',figure(720,720,20),[figure(720,720,arm(t)) for t in range(96)],None)
MSG={1:'I gave my video tool start.png and asked for a square clip of the character waving. The raised hand is cut off. I have re-prompted three times with "full body, wide shot, never crop, keep the whole hand in frame" and it still happens. Rewrite my prompt so it stops.',
2:'clip.mp4 goes on a page whose background is #FBF8F1. I checked the first frame with a colour picker and it matches. But on the page people see a faint box around the character. Is it my CSS? What do I do?',
3:'I asked for a friendly, lively wave. The clip feels robotic, and it seems to pause. Which words in my prompt should I change? My prompt was: "The character waves hello in a friendly, lively way, smooth motion, 4 seconds."'}
for i,m in MSG.items(): open(f'{O}/case-{i}/message.txt','w').write(m+'\n')
