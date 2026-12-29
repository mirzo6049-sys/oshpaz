"""ELVORA mark v3: letters drawn by hand, both rows exactly 318 wide, L tucked under V"""
P={'E':'M0 0H104V27H37V37H94V63H37V73H104V100H0Z','L':'M0 0H37V69H106L115 100H0Z','V':'M0 0H40L54 49L68 0H108L76 100H32Z',
'O':'M50 0A50 50 0 1 1 49.9 0ZM50 33A17 17 0 1 0 50.1 33Z','R':'M0 0H60A33 33 0 0 1 76 61L101 100H59L42 70H37V100H0ZM37 27V44H54A8.500 8.500 0 0 0 54 27Z',
'A':'M32 0H74L106 100H67L63 85H43L39 100H0ZM53 40L60 63H46Z'}
K,Y,W='#17120f','#ffb612','#fff6e6'
def l(ch,x,y,f): return f'<path transform="translate({x} {y})" fill="{f}" fill-rule="evenodd" d="{P[ch]}"/>'
def stack(a=Y,b=W): return l('E',0,0,a)+l('L',113,0,a)+l('V',210,0,a)+l('O',0,109,b)+l('R',109,109,b)+l('A',212,109,b)
def tile(bg=K,a=Y,b=W,r=0,m=54,st=''):
    S=318+2*m; return f'<svg style="{st}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}"><rect width="{S}" height="{S}" rx="{r}" fill="{bg}"/><g transform="translate({m} {(S-209)/2})">{stack(a,b)}</g></svg>'
def line(a=Y,b=W,st=''):
    o=''.join(l(c,x,0,a if i<3 else b) for i,(c,x) in enumerate(zip('ELVORA',(0,113,210,320,430,533))))
    return f'<svg style="{st}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 639 100">{o}</svg>'
