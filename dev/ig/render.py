import asyncio, os, sys
from playwright.async_api import async_playwright
from PIL import Image
D=os.path.dirname(os.path.abspath(__file__))
names=sys.argv[1:] or sorted(f[:-5] for f in os.listdir(D+'/slides') if f.endswith('.html'))
os.makedirs(D+'/master',exist_ok=True);os.makedirs(D+'/final',exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1350},device_scale_factor=2)
        for n in names:
            errs=[];pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
            await pg.goto('file://'+D+'/slides/'+n+'.html')
            await pg.evaluate('document.fonts.ready')
            await pg.wait_for_timeout(300)
            ok=await pg.evaluate("[document.fonts.check('40px Cormorant'),document.fonts.check('italic 40px Cormorant'),document.fonts.check('40px Montserrat')]")
            await pg.screenshot(path=f'{D}/master/{n}.png')
            im=Image.open(f'{D}/master/{n}.png').convert('RGB')
            sm=im.resize((1080,1350),Image.LANCZOS)
            sm.save(f'{D}/final/{n}.jpg',quality=95,subsampling=0)
            print(n,im.size,ok,errs[:2])
        await b.close()
asyncio.run(main())
