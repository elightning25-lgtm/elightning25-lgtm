from pathlib import Path
from datetime import datetime, timezone
from html import escape
import argparse, json, random, urllib.request, urllib.parse

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'assets'
NAME = 'Elisha'
SEASONS = ['SPRING', 'SUMMER', 'AUTUMN', 'WINTER', 'SAKURA']
# Keep the original scene indices stable; insert Sakura after Spring in playback.
SEASON_ORDER = [0, 4, 1, 2, 3]
SECONDS_PER_SEASON = 20
PALETTES = [('#a8e2d0','#77bd80','#468f65','#f6a8c2'),('#a0d6f5','#91c76b','#539b54','#ffda70'),('#f9d5a9','#c0a35f','#a6754a','#f28b52'),('#c4d8e9','#e2edf0','#a7beca','#ffffff'),('#fce3ee','#a0c99f','#86a6a0','#ef9fbe')]

def rect(x,y,w,h,c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'

def sprite(x,y,rows,colors,scale=4):
    return ''.join(rect(x+j*scale,y+i*scale,scale,scale,colors[ch]) for i,row in enumerate(rows) for j,ch in enumerate(row) if ch in colors)

TREE = ['...ggg...','..ggggg..','.ggggggg.','ggggggggg','ggggggggg','.ggggggg.','...bbb...','...bbb...']
SAKURA_TREE = [
    '....ll...ll....',
    '..llppl.llppl..',
    '.lppppplpppppl.',
    'lpphplppphppppl',
    'lpppppppppphppp',
    '.ppdppppdppppl.',
    '..ddppddppdd...',
    '....dbbdbd.....',
    '.....bbb.......',
    '.....bsb.......',
    '....bbbsb......',
]
CHICK = ['..yy....','.yyyy...','.yykyoo.','yyyyyy..','yyyyyy..','.yyyy...','..o.o...']
CAT = ['g....g','gg..gg','gggggg','gkggkg','ggppgg','.gggg.','gggggg','g.gg.g']

def scene(index, dark, weather, night):
    sky,grass,hill,flower=PALETTES[index]
    if night: sky='#25324c'; hill=['#355f5d','#385c50','#76574c','#708395','#495771'][index]; grass=['#477866','#527b5a','#95774e','#aabcca','#617a75'][index]
    rng=random.Random(137+index)
    s=[rect(0,0,900,282,sky)]
    if night:
        for _ in range(36): s.append(rect(rng.randrange(20,880),rng.randrange(15,130),2,2,'#e4ebda'))
        s.extend([rect(750,30,30,30,'#f7e7ae'),rect(760,23,27,26,sky)])
    else:
        s.extend([rect(750,30,32,32,'#ffe39b'),rect(742,38,48,16,'#ffe39b')])
    for x,y in [(34,65),(238,29),(555,79)]:
        s.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;18 0;0 0" dur="11s" repeatCount="indefinite"/>')
        for a,b,w,h in [(0,8,76,12),(12,0,40,20),(52,4,32,16)]: s.append(rect(x+a,y+b,w,h,'#a8b9c9' if night else '#f7f6eb'))
        s.append('</g>')
    if index == 4:
        # A distant, snow-capped mountain in soft Japanese spring colors.
        s.append('<path d="M465 150H480V137H495V122H510V107H525V92H540V77H555V62H575V77H590V92H605V107H620V122H635V137H650V150Z" fill="' + ('#67738c' if night else '#a6b4cc') + '"/>')
        s.append('<path d="M525 92H540V77H555V62H575V77H590V92H579V99H568V92H556V105H544V92Z" fill="' + ('#c5c9e2' if night else '#fff7f5') + '"/>')
    s.append(f'<path d="M0 170V140H45V118H100V99H150V124H205V151H270V134H315V105H375V125H430V148H490V115H545V95H605V120H650V142H710V110H775V130H840V112H900V282H0Z" fill="{hill}"/>')
    s.extend([rect(0,174,900,108,grass),rect(0,262,900,20,hill)])
    for _ in range(55):
        x=rng.randrange(0,895);y=rng.randrange(180,260);s.append(rect(x,y,5,2,hill))
    for x,y,k in [(45,125,7),(130,144,5),(770,128,7),(850,145,5)]:
        if index == 4:
            sakura_colors = {'l':'#ffd7e8','p':'#f2a6c7','h':'#fff0f5','d':'#d979a5','b':'#805460','s':'#aa7580'} if not night else {'l':'#f1bfdf','p':'#d998c5','h':'#ffe3f1','d':'#aa6b99','b':'#68495b','s':'#8b6375'}
            scale = k
            tx = max(3, min(900-15*scale, x-3*scale))
            ty = y-3*scale
            s.append(sprite(tx,ty,SAKURA_TREE,sakura_colors,scale))
            for _ in range(12):
                px = rng.randrange(tx,tx+15*scale)
                py = rng.randrange(y+8*scale,y+8*scale+10)
                s.append(rect(px,py,3,2,'#f7b7d2'))
        else:
            s.append(sprite(x,y,TREE,{'g':flower if index in (0,2,3) else '#438554','b':'#795548'},k))
    # Cabin and its roof, window, and door
    s.extend([rect(300,130,130,92,'#dfb382'),rect(310,140,110,82,'#eac79b'),rect(287,119,156,14,'#774c54'),rect(301,105,128,14,'#925663'),rect(315,91,100,14,'#ac6870'),rect(330,77,70,14,'#ac6870'),rect(348,63,35,14,'#ac6870'),rect(350,173,29,49,'#805949'),rect(314,150,25,24,'#704b4c'),rect(319,155,15,14,'#ffe1a1' if night else '#a5dddf'),rect(392,150,25,24,'#704b4c'),rect(397,155,15,14,'#ffe1a1' if night else '#a5dddf'),rect(372,196,3,3,'#f2ce82')])
    # vegetable beds
    for x in (490,560,630):
        s.extend([rect(x,206,58,40,'#805748'),rect(x+4,210,50,32,'#ae7b58')])
        for dx in (10,25,40):
            for yy in (214,230):
                s.extend([rect(x+dx,yy,5,9,'#477b48'),rect(x+dx-2,yy+4,9,5,flower)])
    # Fence and flowers
    for x in range(11,265,22): s.append(rect(x,210,5,25,'#f0d4aa'))
    s.extend([rect(11,216,246,4,'#f0d4aa'),rect(11,228,246,4,'#f0d4aa')])
    for x in (22,96,180,266,450,710,740,810,875):
        y=rng.randrange(238,257);s.extend([rect(x,y,3,8,'#50885a'),rect(x-3,y-4,9,6,flower),rect(x,y-2,3,2,'#f5d275')])
    s.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;40 0;0 0" dur="8s" repeatCount="indefinite"/>')
    s.append(sprite(185,238,CHICK,{'y':'#ffe08c','k':'#392e3c','o':'#e98b56'},3));s.append('</g>')
    s.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;-24 0;0 0" dur="7s" repeatCount="indefinite"/>')
    s.append(sprite(745,229,CAT,{'g':'#d39768','k':'#382c39','p':'#edb4b3'},4));s.append('</g>')
    if weather in ('RAIN','STORM') or index==3:
        snow=index==3 and weather not in ('RAIN','STORM')
        for _ in range(24):
            x=rng.randrange(0,900);y=rng.randrange(0,180)
            s.append(f'<g opacity=".65">{rect(x,y,3 if snow else 2,3 if snow else 12,"#fff" if snow else "#a9d9f7")}<animateTransform attributeName="transform" type="translate" values="0 -40;0 100" dur="{rng.choice([2,3,4])}s" repeatCount="indefinite"/></g>')
    if index == 4:
        # Petals drift independently and stay inside the landscape.
        s.append('<svg x="0" y="0" width="900" height="282" viewBox="0 0 900 282" overflow="hidden">')
        for i in range(42):
            x = rng.randrange(-20,920)
            duration = rng.uniform(7,14)
            phase = rng.uniform(0,duration)
            drift = rng.choice([-1,1])*rng.randrange(18,75)
            color = rng.choice(['#ffe3f0','#f5a4c8','#e78cb5','#fff2f7'])
            s.append(f'<g><animateTransform attributeName="transform" type="translate" values="{x} -12;{x+drift//2} 90;{x+drift} 190;{x+drift//2} 296" keyTimes="0;.33;.66;1" dur="{duration:.2f}s" begin="-{phase:.2f}s" repeatCount="indefinite"/><path d="M0 0H4V2H6V5H3V7H1V4H-1V2H0Z" fill="{color}"><animateTransform attributeName="transform" type="rotate" from="0 2 3" to="360 2 3" dur="{rng.uniform(2,5):.2f}s" repeatCount="indefinite"/></path></g>')
        s.append('</svg>')
    s.append(rect(20,16,174,26,'#263c3c' if dark else '#fff2d5'))
    s.append(f'<text x="30" y="34" font-size="12" font-family="monospace" font-weight="bold" fill="{"#e5edd7" if dark else "#405a4b"}">{SEASONS[index]} / {weather}</text>')
    return ''.join(s)

def svg(content,w,h,bg):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><rect width="{w}" height="{h}" rx="12" fill="{bg}"/>{content}</svg>'

def banner(dark, weather, night):
    bg='#192a30' if dark else '#fff4db'; fg='#f8e8c3' if dark else '#344f47'; muted='#9ab8ac' if dark else '#638477'
    parts=[f'<text x="450" y="38" font-family="monospace" font-size="26" font-weight="bold" text-anchor="middle" fill="{fg}">{escape(NAME)}\'s Living Pixel Farm</text>',f'<text x="450" y="61" font-family="monospace" font-size="12" letter-spacing="2" text-anchor="middle" fill="{muted}">GROWING ONE IDEA AT A TIME</text>','<g transform="translate(0 76)">']
    count = len(SEASON_ORDER)
    key_times = ';'.join(f'{j/count:g}' for j in range(count+1))
    for i in SEASON_ORDER:
        values = ['1' if j == i else '0' for j in SEASON_ORDER]
        values.append(values[0])
        parts.append(f'<g opacity="{values[0]}"><animate attributeName="opacity" values="{";".join(values)}" keyTimes="{key_times}" calcMode="discrete" dur="{count*SECONDS_PER_SEASON}s" repeatCount="indefinite"/>{scene(i,dark,weather,night)}</g>')
    parts.append('</g>')
    parts.append(f'<text x="450" y="383" text-anchor="middle" font-family="monospace" font-size="12" fill="{muted}">PLANT IDEAS  /  LEARN DAILY  /  KEEP GROWING</text>')
    return svg(''.join(parts),900,400,bg)

def backpack(dark):
    bg='#192a30' if dark else '#fff4db'; fg='#f8e8c3' if dark else '#344f47'; tile='#29434a' if dark else '#e9d9b5'
    # Edit these labels to match the tools and interests you actually use.
    items=[('DATA','#80b9ad'),('SCIENCE','#d6a3c6'),('DESIGN','#e9b578'),('CODE','#9db8e5'),('RESEARCH','#a1bd78'),('LEARNING','#d99786')]
    p=[f'<text x="450" y="34" text-anchor="middle" font-family="monospace" font-weight="bold" font-size="20" fill="{fg}">MY INVENTORY</text>']
    for i,(label,c) in enumerate(items):
        x=30+i*141;p.append(f'<rect x="{x}" y="52" width="135" height="80" rx="5" fill="{tile}"/>');p.extend([rect(x+53,66,28,28,c),rect(x+59,72,16,16,bg),rect(x+64,77,6,6,c),f'<text x="{x+67.5}" y="119" text-anchor="middle" font-size="12" font-family="monospace" fill="{fg}">{label}</text>'])
    return svg(''.join(p),900,150,bg)

def conditions(lat,lon):
    if lat is None or lon is None: return 'CLEAR',False
    try:
        url='https://api.open-meteo.com/v1/forecast?'+urllib.parse.urlencode({'latitude':lat,'longitude':lon,'current':'weather_code,is_day','timezone':'auto'})
        with urllib.request.urlopen(url,timeout=12) as r: d=json.load(r)['current']
        code=int(d['weather_code']); return ('STORM' if code>=95 else 'RAIN' if code>=51 and code not in (71,73,75,77,85,86) else 'CLOUDY' if code>=2 else 'CLEAR'),not bool(d['is_day'])
    except Exception as e:
        print('Weather unavailable; using decorative clear sky:',e); return 'CLEAR',False

def main():
    p=argparse.ArgumentParser();p.add_argument('--lat',type=float);p.add_argument('--lon',type=float);p.add_argument('--night',action='store_true');a=p.parse_args()
    w,n=conditions(a.lat,a.lon); n=n or a.night; OUT.mkdir(exist_ok=True)
    for dark in (False,True):
        suffix='dark' if dark else 'light'; (OUT/f'farm-five-seasons-{suffix}.svg').write_text(banner(dark,w,n),encoding='utf-8');(OUT/f'inventory-{suffix}.svg').write_text(backpack(dark),encoding='utf-8')
if __name__=='__main__': main()
