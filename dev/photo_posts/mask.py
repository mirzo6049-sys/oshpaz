import sys
from PIL import Image
from rembg import remove,new_session
s=new_session(sys.argv[1])
U='/mnt/user-data/uploads/'
for n,f in (('chef','52bf5256-image.jpg'),('clean','3a275669-image.jpg'),('guide','f1478ea7-image.jpg')):
    im=Image.open(U+f).convert('RGB'); im.save(f'build/{n}.jpg',quality=96); m=remove(im,session=s,only_mask=True,post_process_mask=False); m.save(f'build/{n}_{sys.argv[1]}.png')
