import sys
from PIL import Image
out, hgt, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims=[Image.open(f).convert("RGB") for f in files]
ims=[i.resize((round(i.width*hgt/i.height), hgt), Image.LANCZOS) for i in ims]
W=sum(i.width for i in ims)+16*(len(ims)+1)
s=Image.new("RGB",(W,hgt+32),"#8a8a92"); x=16
for i in ims: s.paste(i,(x,16)); x+=i.width+16
s.save(out)
