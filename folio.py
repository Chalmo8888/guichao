"""Typeset the final camera and sound breakdown using the cut's 24 fps time base."""
from screen import *
import cv2
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

W,H=1200,750
FONTS={'song':'STZHONGS.TTF','sans':'msyh.ttc','num':'consola.ttf','roman':'times.ttf'}
for key,font in FONTS.items():pdfmetrics.registerFont(TTFont(key,'C:/Windows/Fonts/'+font))
nice()
cv2.setNumThreads(2)
f=load(1)
p=f.folder
work=p/'工作区'/'tmp'/'pdfs'
work.mkdir(exist_ok=True,parents=True)
out=p/'归潮 · 分镜手册.pdf'
temp=work/'master.pdf'
doc=canvas.Canvas(str(temp),pagesize=(W,H),pageCompression=1)
doc.setTitle('归潮 · 分镜手册')
doc.setSubject('从星环到一滴水，25 个镜头的美术、摄影与声音设计')
doc.setAuthor('归潮')
def plate(j,w=1504,k=None):
    r=field(f,j)
    m=p/'镜头'/(r['id']+'.mp4')
    n=round((r['end']-r['start'])*24)
    if k is None:k=r['frame']-round(r['start']*24)
    if k<0:k=n+k
    path=work/(r['id']+'_'+str(k)+'_'+str(w)+'.jpg')
    if not path.exists() or path.stat().st_mtime<m.stat().st_mtime:
        cap=cv2.VideoCapture(str(m),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,2])
        cap.set(cv2.CAP_PROP_POS_FRAMES,k)
        ok,img=cap.read();assert ok,(j,k)
        cap.release()
        im=cv2.resize(img,(w,round(w*.425)),interpolation=cv2.INTER_AREA)
        cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,97])[1].tofile(str(path))
    return path
def block(x,y,w,h,color):
    doc.setFillColor(HexColor(color));doc.rect(x,H-y-h,w,h,stroke=0,fill=1)
def stroke(x,y,x2,y2,color,lw=1):
    doc.setStrokeColor(HexColor(color));doc.setLineWidth(lw);doc.line(x,H-y,x2,H-y2)
def emblem(x,y,r,color):
    doc.setStrokeColor(HexColor(color));doc.setLineWidth(.066*r)
    doc.circle(x,H-y,r)
    doc.arc(x-.36*r,H-y-.13*r,x+.36*r,H-y+.59*r,startAng=-38,extent=256)
    for t in [.19,.414]:
        b=doc.beginPath()
        for i,z in enumerate(np.linspace(-.667,.667,32)):
            (b.lineTo if i else b.moveTo)(x+r*z,H-y-t*r+math.sin(z*7.32)*.081*r)
        doc.drawPath(b)
def title(x,y,s,size=16,font='sans',col=None,right=False,track=0,maxw=1190):
    w=pdfmetrics.stringWidth(s,font,size)+max(0,len(s)-1)*track
    if right:x-=w
    if w>maxw or x<-.1 or x+w>W+.2:raise ValueError((pageNo,s,round(x),round(w),maxw))
    doc.setFillColor(HexColor(col or ink))
    b=doc.beginText(x,H-y)
    b.setFont(font,size);b.setCharSpace(track);b.textOut(s);b.setCharSpace(0)
    doc.drawText(b)
def paragraph(x,y,body,size=16,lead=28,font='sans',color=None,w=369):
    for i,line in enumerate(body.split('|')):title(x,y+lead*i,line,size,font,color,maxw=w)
def image(path,x,y,w):
    doc.drawImage(str(path),x,H-y-w*.425,w,w*.425)
def start(n,label,dark=False,frame=True):
    global pageNo,bg,ink,second,gold,line
    pageNo=n
    doc.bookmarkPage('p'+str(n));doc.addOutlineEntry(label,'p'+str(n))
    bg,ink,second,gold,line=('#0b1219','#f2e8d9','#abb6bb','#eac48d','#31404a') if dark else ('#f4f0e7','#172530','#53646a','#926430','#d2cabd')
    block(0,0,W,H,bg)
    if not frame:return
    title(52,42,'归潮',16,'song',ink,track=3)
    title(115,41,'THE RETURNING TIDE',10,'roman',second,track=1.9)
    title(1148,42,label,13,'sans',second,True,1.1)
    stroke(52,61,1148,61,line,.85)
    stroke(52,699,1148,699,line,.85)
    title(52,727,'分镜手册',12,'sans',second,track=1.5)
    title(1148,728,f'{n:02d}   /   12',13,'num',second,True)
def tc(sec):
    n=round(sec*24)
    return f'{n//1440:02d}:{n//24%60:02d}:{n%24:02d}'
def legend(j,x,y,w,large=False):
    a,b=f.CUTS[j:j+2];name=f.NOTES[j].split(' / ')[0]
    title(x,y,f'M{j:02d}',16 if large else 13,'num',gold)
    title(x+(50 if large else 41),y,name,24 if large else 19,'song',track=2)
    title(x+w,y-1,tc(a)+'  /  '+tc(b),14 if large else 13,'num',second,True)
def cover():
    start(1,'归潮 · 分镜手册',True,False)
    image(plate(4,2400),0,0,W)
    block(0,510,W,2,'#ac8252')
    title(57,622,'归潮',77,'song',track=21)
    title(61,670,'THE RETURNING TIDE',17,'roman',gold,track=4.1)
    stroke(811,569,811,671,line)
    emblem(872,596,28,gold)
    title(1143,602,'分镜手册',25,'song',ink,True,5)
    title(1143,646,'25 个镜头    /    2 分 10 秒',17,'sans',ink,True,1)
    title(1143,674,'3840 × 1632     24 FPS',13,'num',second,True,1.2)
    doc.showPage()
def art():
    start(2,'美术开发')
    image(p/'样片'/'美术概念 · 干港.png',52,90,661)
    image(plate(4),52,389,661)
    x=756
    title(x,126,'天上的海，',36,'song')
    title(x,177,'地上的铃。',36,'song')
    title(x,231,'01    概念画',17,'sans',gold)
    paragraph(x,268,'先把海从港口移走。船体搁浅，灯塔|守着断桥，视线沿锚链走向红浮标。|头顶那道亮弧，藏着海水的去处。',18,30,'song',ink)
    title(x,359,'ImageGen     /     干港概念设计',12,'sans',second)
    stroke(x,389,1148,389,line)
    title(x,433,'02    正片镜头',17,'sans',gold)
    paragraph(x,472,'链环、铆钉和铜铃都有立体结构。|镜头沿地面滑过时，脚下的盐块掠过|画面，远处的货船几乎静止不动。',18,30,'song',ink)
    paragraph(x,592,'同一个港口要拍两遍。第一遍由盐壳|反射日光，第二遍换成了起伏的海面。',17,29,'song',second)
    title(x,662,'M04     /     3840 × 1632',13,'num',gold)
    doc.showPage()
chapters=[
 ('天边的一道白线','序幕',1,'日光沿星球边缘爬升。等到镜头退远，才发现那道|雪白的亮线，正围着一颗干涸的行星旋转。','弦乐留下三个音，暂时不让旋律落回原处。',
   [(0,'先给一线光，再让星球的弧面占据画幅。|升起的日光短暂照亮大气层。'),(2,'从轨道切回地面。镜头掠过盐滩，|搁浅的货船把红浮标衬得很小。')]),
 ('最后一条港规','干港',5,'浮标还在，铃却没有响。铜锈下露出一道圆形刻痕，|两条浪纹从太阳下方穿过。','只留下轻微的金属摩擦声。真正的铃声要等到最后。',
   [(3,'机位降到锚链的高度，焦点从盐晶|移向铁环。链条一直通到浮标脚下。'),(4,'沿浮标缓慢侧移，露出灯塔和货船。|这里已经一万年没有潮水。')]),
 ('谁替大地保管海水','冰库',7,'镜头对准闸门中心。外环仍在转动，内圈的锁扣|依次点亮，冰体后方露出暖色的行星。','把锚链的金属声移到太空，转成闸门开锁的节奏。',
   [(6,'贴近碎冰向前穿行。前景从镜头边缘|掠过，冰库的轮廓在后方逐渐合拢。'),(8,'亮光扫过锁扣。再次出现的海纹，|和先前刻在铜铃上的一模一样。')]),
 ('把海还给岸','释放',11,'机位回到港口。星环碎成一场逆光的火雨，浮标|只占画面一角，火痕却划过了整片天空。','先听见闸门脱开，再让低音跟随冰体进入大气层。',
   [(9,'闸门向四周退让。镜头跟住中间那块|冰，穿过锁环，看见下方的弧形地平线。'),(10,'镜头再次退回轨道，冰环向内收拢。|从太空看，海水开始沿着地平线燃烧。')]),
 ('一场火，落成一滴雨','凝结',14,'蒸汽散开，镜头还跟着同一个亮点。直到一只倒悬|的铜铃出现在水滴里，观众才知道它有多小。','火焰的轰鸣先退走。留出几秒安静，等水滴落下。',
   [(12,'从浮标脚下向上望。挑出最亮的一道|火痕，顺着它的斜线切入下一个镜头。'),(13,'贴近冰体，跟着它冲进云层。灼热的|外缘熄灭，只剩一层透明的水膜。')]),
 ('水先找到了铁','第一滴',15,'第一滴水砸在红漆上。薄膜摊开，边缘竖起一圈|细小的尖峰，中心回弹的水柱又落了回去。','水滴接触金属的声音落在 87.790 秒。远雷晚于闪电。',
   [(16,'沿原先那条锚链回到地面。雨填满盐缝，|每个落点各自荡开一圈细纹。'),(17,'切向码头。闪电照亮断桥，旋转的灯光|穿过雨幕，四盏岸灯映在浅水里。')]),
 ('第一次离开地面','涨潮',19,'镜头沉入水下，向上望着刚刚浮起的底舱。光从|波峰间漏下来，气泡沿绷紧的链环上升。','进入水下时，雨声突然远去，铁链的振动留了下来。',
   [(18,'第一道浪绕过浮标，泡沫聚在迎水面。|浮标先倾斜，随后被水托起。'),(20,'镜头随浪抬回水面。第二次侧浪过去，|浮标向另一侧回摆，云后露出日光。')]),
 ('听。','归港',22,'镜头靠近钟口。钟舌碰到内壁，附着在铜沿的水珠|被震落。焦点从钟舌移向发亮的海纹。','四声铜铃逐渐变轻，最后一下留在拉远的港口全景里。',
   [(21,'太阳重新照到锈迹上。旁白只剩下|一个字，镜头推近，等那一下碰撞。'),(23,'慢慢退开，灯塔、断桥、浮标和货船|重回同一个画面。盐滩已在水下。')])]

def chapter(num,c):
    headline,section,j,copy,sound,other=c
    start(num+3,'第 '+str(num+1).zfill(2)+' 章    /    '+section,num in (0,2,3,6))
    title(52,131,headline,35,'song',track=2)
    image(plate(j),52,169,667)
    legend(j,52,499,667,True)
    paragraph(52,548,copy,20,33,'song',ink,666)
    stroke(52,612,719,612,line,.7)
    title(52,655,'声音',15,'sans',gold,track=2)
    title(122,655,sound,16,'sans',second,maxw=592)
    for k,(n,s) in enumerate(other):
        x=765;y=91+k*302
        image(plate(n,984),x,y,383)
        legend(n,x,y+197,383)
        paragraph(x,y+236,s,16,26,'song',second,384)
    doc.showPage()
def match():
    start(11,'剪辑与声音')
    title(52,128,'藏在蒸汽里的剪接',36,'song',track=2)
    for j,k,x,code in [(13,-1,52,'01:21:23'),(14,0,610,'01:22:00')]:
        image(plate(j,1200,k),x,166,538)
        title(x,422,'M'+str(j),15,'num',gold)
        title(x+53,422,'出画前最后一帧' if j==13 else '切入后第一帧',15,'sans',second)
        title(x+538,422,code,15,'num',second,True)
    paragraph(52,470,'两台摄影机在这里交接。上一刻还在跟着融化的冰穿过大气层，下一刻已到了浮标上方。|先保持亮点的位置和大小，等蒸汽散开，再让港口的倒影出现在水滴里。',20,31,'song',ink,1080)
    stroke(52,537,1148,537,line,.8)
    title(52,581,'从「听」到四声铃',22,'song')
    title(1148,579,'时间码按 分 / 秒 / 帧 记录，每秒 24 帧',13,'sans',second,True)
    for k,(at,event) in enumerate([(110.43,'旁白'),(112.3125,'第一声'),(113.770833333,'第二声'),(115.270833333,'第三声'),(118.270833333,'第四声')]):
        x=53+k*222
        val=math.floor(at*24)
        label=f'{val//1440:02d}:{val//24%60:02d}:{val%24:02d}'
        title(x,627,event,15,'sans',second)
        title(x,663,label,22,'num',gold)
        title(x+111,660,f'{at:.4f} 秒',12,'sans',second)
    doc.showPage()
def last():
    start(12,'尾声',True,False)
    image(plate(24,2400),0,0,W)
    title(52,579,'星环不见了。',37,'song',track=2)
    title(52,628,'开场的三个音再次响起。蓝色的海，已经回到了星球表面。',20,'song',second)
    legend(24,801,579,347)
    title(1148,627,'蓝色行星    /    片名',15,'sans',gold,True)
    stroke(52,689,1148,689,line,.65)
    title(52,722,'归潮    /    分镜手册',13,'sans',second)
    title(1148,722,'12   /   12',13,'num',second,True)
    doc.showPage()

cover();art()
for n,chapter_info in enumerate(chapters):
    chapter(n,chapter_info)
    print('Chapter',n+1,flush=True)
match();last();doc.save()
pdf=PdfReader(str(temp));assert len(pdf.pages)==12
content=''.join(page.extract_text() for page in pdf.pages)
assert all(f'M{i:02}' in content for i in range(25))
assert all(x in content for x in ['铜铃','归潮','星环不见了','一万年','锚链','01:21:23'])
temp.replace(out)
print('Folio',out.name,len(pdf.pages),out.stat().st_size,flush=True)
