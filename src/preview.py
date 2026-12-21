from PIL import Image,ImageDraw,ImageFont
from artwork import sets,files,names,titles
from pathlib import Path
import sys
P=Path(sys.argv[1])
output=Path(sys.argv[2])
im=Image.new('RGB',(1160,120 + 270*len(sets)),'#F7F6F0')
d=ImageDraw.Draw(im)
def font(name,size): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+name+'.ttf',size)
d.text((36,24),'Zwierzoszachy',font=font('DejaVuSerif-Bold',41),fill='#243E37')
for r,(variant,keys) in enumerate(sets.items()):
 y=104+r*270
 d.text((39,y),titles[variant],font=font('DejaVuSans-Bold',24),fill='#31574F')
 for i,k in enumerate(keys):
  x=35+i*222
  a=Image.open(P/variant/(files[k]+'.png')).convert('RGBA').resize((166,166),Image.Resampling.LANCZOS)
  im.paste(a,(x+18,y+42),a)
  d.text((x+101,y+217),names[k],font=font('DejaVuSans-Bold',19),fill='#243E37',anchor='mt')
im.save(output,optimize=True)
