import sys,glob
from PIL import Image
n=sys.argv[1]; fs=sorted(glob.glob(f'build/{n}-s*.jpg')); W=Image.new('RGB',(len(fs)*270,480))
for i,f in enumerate(fs): im=Image.open(f); im.thumbnail((270,480)); W.paste(im,(i*270,0))
W.save(f'build/sheet-{n}.jpg')
