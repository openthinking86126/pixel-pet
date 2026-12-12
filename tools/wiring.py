from PIL import Image,ImageDraw,ImageFont
o=Image.new('RGB',(1680,1220),'#0c1724')
d=ImageDraw.Draw(o)
mint='#7df0c8';white='#f2f8ff';gray='#9fb8ce'
def text(x,y,s,size,clr=white,anchor='lm'):
    d.text((x,y),s,font=ImageFont.truetype('assets/fonts/lato/Lato-Bold.ttf',size),fill=clr,anchor=anchor)
text(94,80,'PIXEL PET    /    01                                    WIRING GUIDE',26,mint)
text(96,184,'Give Dot a tiny screen.',76)
im=Image.open('assets/idle.png').resize((185,185));o.paste(im,(1377,44),im)
text(96,287,'ESP32-S3   ·   N16R8',38)
text(1570,287,'ST7789   ·   240 × 240',38,white,'rm')
for i,(a,b,role,col) in enumerate([
    ('3V3','VCC','Power','#ff9283'),('GND','GND','Ground','#98a7ba'),
    ('GPIO 11','DIN','SPI data','#8fbaff'),('GPIO 12','CLK','SPI clock','#eebb68'),
    ('GPIO 10','CS','Chip select','#d1a5ff'),('GPIO 9','DC','Data / command','#66e1da'),
    ('GPIO 8','RST','Reset','#f695b6'),('3V3','BL','Backlight enable','#b6df7f')]):
    y=390+i*88
    text(100,y,a,40);text(1570,y,b,40,white,'rm')
    for x1,x2 in [(375,635),(1045,1305)]:
        d.line((x1,y,x2,y),fill=col,width=5)
    for x in (375,1305):d.ellipse((x-9,y-9,x+9,y+9),col)
    text(840,y,role,32,col,'mm')
text(97,1105,'Use the board’s native USB port. Wire with power disconnected.',32)
text(97,1162,'For Waveshare 1.3″ LCD Module 15867. Match labels, not physical pin order.',30,gray)
o.save('docs/wiring.png')
