"""Original title lettering for the animated final shot. Coordinates are hand-set outline controls.
The same paths feed the film, the prints, and the scalable title master. No installed face is required.
"""
import math,re
from pathlib import Path
import numpy as np
from PIL import Image

# 归. The foot of the second stroke is the leading edge of the tide.
GUI=[
'M133 169 C168 177 213 192 247 208 L225 226 C219 329 219 486 219 580 C219 614 224 639 226 652 C210 680 164 702 130 711 C137 605 143 528 143 410 C143 322 142 221 133 169 Z',
'M345 42 C394 54 447 73 468 92 L441 114 C434 266 446 411 422 568 C396 770 304 915 -36 1019 C142 936 284 797 318 611 C349 439 353 228 345 42 Z',
'M489 191 C597 202 711 195 820 179 L877 117 L964 187 L925 222 C912 414 916 631 923 796 C925 843 902 878 824 925 C839 667 839 432 836 215 C719 221 598 227 516 240 Z',
'M509 482 C617 488 737 469 848 451 L859 489 C741 494 613 514 535 524 Z',
'M308 877 C486 721 617 746 776 771 C904 791 1009 759 1108 679 C1030 797 903 849 747 809 C571 765 452 789 308 877 Z'
]
# 潮. Copper drops, then the sun over two waterlines and a long hook.
CHAO=[
'M49 56 C105 100 196 105 199 175 C201 219 166 244 145 214 C127 191 135 154 49 56 Z',
'M-9 308 C38 345 140 354 143 419 C148 469 102 490 85 456 C67 423 86 411 -9 308 Z',
'M-13 729 C50 734 78 717 105 652 C151 537 181 426 235 257 C213 469 161 644 153 718 C146 773 190 841 155 903 C138 936 95 930 81 895 C66 855 110 793 47 755 C32 744 5 737 -13 729 Z',
'M241 164 C353 168 445 157 528 151 L573 100 L640 163 L627 181 C484 183 371 195 256 201 Z',
'M389 16 C433 24 470 37 493 55 L465 77 L461 294 L396 303 C404 200 396 89 389 16 Z',
'M270 260 L345 287 C341 415 341 528 345 613 C345 633 305 652 269 668 C277 532 278 357 270 260 Z',
'M320 292 L499 276 L539 233 L605 283 L580 311 L581 598 C579 619 546 634 511 644 L514 306 L321 320 Z',
'M326 440 L526 429 L528 459 L321 471 Z',
'M320 598 L528 581 L531 612 L320 629 Z',
'M389 610 L464 603 C457 724 466 856 460 918 C457 952 416 980 380 998 C393 882 396 771 389 610 Z',
'M193 757 C300 758 441 743 518 735 L551 685 L601 744 L586 760 C470 769 310 781 209 792 Z',
'M669 95 L751 128 C746 291 757 478 726 645 C694 818 623 934 473 1017 C604 888 645 780 663 577 C674 407 677 226 669 95 Z',
'M723 128 L889 115 L939 61 L1011 123 L982 155 C975 392 985 685 982 841 C981 919 970 959 868 995 C861 944 830 923 743 888 C812 897 857 901 881 892 C896 887 901 872 901 844 L902 146 L730 157 Z',
'M722 366 L918 352 L919 384 L717 397 Z',
'M704 615 L916 603 L916 635 L693 646 Z'
]

# Inscriptional capitals. The hairlines are widened slightly for the HD reduction.
ROMAN={
'T':(82,['M2 0 L80 0 L82 23 L79 23 C77 11 73 6 62 6 L48 6 L48 84 C48 96 53 96 61 97 L61 100 L21 100 L21 97 C31 96 34 94 34 84 L34 6 L20 6 C10 6 6 11 3 23 L0 23 Z']),
'H':(101,['M1 0 L40 0 L40 3 C29 4 28 6 28 16 L28 45 L73 45 L73 16 C73 6 71 4 61 3 L61 0 L100 0 L100 3 C89 4 87 6 87 16 L87 84 C87 94 89 96 100 97 L100 100 L61 100 L61 97 C71 96 73 94 73 84 L73 51 L28 51 L28 84 C28 94 30 96 40 97 L40 100 L1 100 L1 97 C11 96 13 94 13 84 L13 16 C13 6 11 4 1 3 Z']),
'E':(80,['M1 0 L73 0 L75 22 L72 22 C69 9 67 6 53 6 L28 6 L28 45 L48 45 C58 45 59 40 61 31 L64 31 L64 65 L61 65 C59 54 57 51 48 51 L28 51 L28 88 C28 93 31 94 41 94 L52 94 C65 94 71 89 78 74 L81 74 L74 100 L1 100 L1 97 C11 96 13 94 13 84 L13 16 C13 6 10 4 1 3 Z']),
'R':(93,['M1 0 L42 0 C63 0 78 7 78 25 C78 40 66 49 52 52 L78 86 C83 93 88 97 95 97 L95 100 L71 100 L36 54 L28 54 L28 84 C28 94 30 96 40 97 L40 100 L1 100 L1 97 C11 96 13 94 13 84 L13 16 C13 6 11 4 1 3 Z M28 49 C47 49 62 45 62 27 C62 7 48 4 28 6 Z']),
'U':(99,['M1 0 L40 0 L40 3 C29 4 28 6 28 16 L28 64 C28 86 36 94 55 94 C74 94 81 83 81 64 L81 23 C81 9 79 4 67 3 L67 0 L100 0 L100 3 C90 4 88 8 88 23 L88 64 C88 90 74 102 49 102 C25 102 13 90 13 66 L13 16 C13 6 11 4 1 3 Z']),
'N':(102,['M0 0 L25 0 L82 74 L82 23 C82 9 80 4 68 3 L68 0 L102 0 L102 3 C92 4 89 8 89 23 L89 102 L85 102 L20 19 L20 78 C20 91 23 96 34 97 L34 100 L0 100 L0 97 C10 96 13 92 13 78 L13 13 C9 6 6 4 0 3 Z']),
'I':(42,['M1 0 L41 0 L41 3 C31 4 28 6 28 16 L28 84 C28 94 30 96 41 97 L41 100 L1 100 L1 97 C11 96 14 94 14 84 L14 16 C14 6 12 4 1 3 Z']),
'G':(100,['M88 1 L90 30 L86 30 C81 14 70 4 54 4 C31 4 19 24 19 51 C19 79 35 96 57 96 C66 96 75 93 75 88 L75 68 C75 58 73 56 62 55 L62 52 L100 52 L100 55 C91 56 89 58 89 68 L89 93 C81 98 67 102 54 102 C23 102 2 82 2 52 C2 22 24 -2 54 -2 C69 -2 75 3 81 4 C84 4 86 2 86 1 Z']),
'D':(98,['M1 0 L40 0 C77 0 96 19 96 49 C96 78 75 100 40 100 L1 100 L1 97 C11 96 13 94 13 84 L13 16 C13 6 11 4 1 3 Z M28 6 L28 89 C28 94 32 95 42 95 C63 95 79 80 79 50 C79 18 60 3 28 6 Z'])
}

# All coordinates below are in the same 1000-unit ideograph em.
GAP=1224
CENTER=1110
EN_BASE=1195
def groups():
    yield 'return',0,0,1,GUI
    yield 'tide',GAP,0,1,CHAO
    pen=0;roman=[]
    for s in 'THE RETURNING TIDE':
        if s==' ':
            pen+=65
            continue
        adv,p=ROMAN[s]
        roman.append((s,pen,p))
        pen+=adv+29
    mag=1760/(pen-29)
    for n,(s,x,p) in enumerate(roman):
        yield f'{s}{n:02d}',CENTER-880+x*mag,EN_BASE,mag,p
def flatten(d):
    tokens=iter(re.findall(r'[MLCZ]|[-+]?\d+(?:\.\d+)?',d))
    def pt():return float(next(tokens)),float(next(tokens))
    rings=[]
    for op in tokens:
        if op=='M':verts=[pt()]
        elif op=='L':verts.append(pt())
        elif op=='C':
            a,b=verts[-1];c,e=pt();f,g=pt();h,j=pt()
            count=round(min(112,max(12,(math.hypot(a-c,b-e)+math.hypot(c-f,e-g)+math.hypot(f-h,g-j))**.5*2.5)))
            for n in range(1,count+1):
                t=n/count;s=1-t
                verts.append((a*s**3+3*c*s*s*t+3*f*s*t*t+h*t**3,b*s**3+3*e*s*s*t+3*g*s*t*t+j*t**3))
        elif op=='Z':rings.append(np.asarray(verts))
        else:raise ValueError(op)
    return rings

def draw(size,em=None,anchor=(.5,.492),samples=6):
    import cv2
    cv2.setNumThreads(2)
    w,h=size
    m=em or .212*h
    left=w*anchor[0]-m*CENTER/1000
    top=h*anchor[1]-.659*m
    x0=max(0,math.floor(left-m*.17)-3)
    x1=min(w,math.ceil(left+m*2.41)+3)
    y0=max(0,math.floor(top-m*.1)-3)
    y1=min(h,math.ceil(top+m*1.46)+3)
    cache=np.zeros(((y1-y0)*samples,(x1-x0)*samples),dtype='u1')
    for k,x,y,s,paths in groups():
        off=np.asarray([left-x0+m*x*.001,top-y0+m*y*.001])*samples
        for outline in paths:
            rings=[np.rint((a*(m*s*samples*.001)+off)*32).astype('i4') for a in flatten(outline)]
            cv2.fillPoly(cache,rings,255,lineType=cv2.LINE_8,shift=5)
    image=np.zeros((h,w),dtype='u1')
    image[y0:y1,x0:x1]=cv2.resize(cache,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    return Image.fromarray(image)

def svg(dest):
    lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -42 2340 1456" width="2340" height="1456" role="img" aria-labelledby="caption">',
        '<title id="caption">归潮 · THE RETURNING TIDE</title>',
        '<g fill="#dba660" fill-rule="evenodd">']
    for name,x,y,scale,paths in groups():
        lines.append(f'<g id="{name}" transform="translate({x:.6f},{y:.6f}) scale({scale:.8f})">')
        for d in paths:lines.append(f'<path d="{d}"/>')
        lines.append('</g>')
    lines+=['</g>','</svg>','']
    dest.write_text('\n'.join(lines),encoding='utf8')

if __name__=='__main__':
    root=Path(__file__).resolve().parent/'01_归潮'
    svg(root/'三维工程/归潮 · 题字.svg')
    out=root/'工作区/片尾'
    out.mkdir(exist_ok=True,parents=True)
    for px in [368,150]:
        draw((round(px*3.4),round(px*1.82)),px,(.5,.49)).save(out/f'字形{px}.png')
