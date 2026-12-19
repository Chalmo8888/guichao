"""Readable Chinese phrase breaks paired with the five Mandarin recordings."""
from pathlib import Path
import re
ZH=[
    (21.125,23.,'港口最后一条规定'),
    (23.,25.,'是不许摘掉那只铃铛'),
    (29.5,33.,'哪怕，潮水已经退去了一万年'),
    (41.25,43.75,'为了躲过那场漫长的酷暑'),
    (43.75,46.625,'我们把整片海送上了天空'),
    (49.375,51.75,'约好了，等大地凉下来'),
    (51.75,53.25,'就把它还给岸'),
    (110.5,111.5,'听')]
def count(s):return ''.join(re.findall('[一-龥]',s))
def srt(script):
    def stamp(t):
        k=round(t*1000)
        return f'{k//3600000:02d}:{k//60000%60:02d}:{k//1000%60:02d},{k%1000:03d}'
    return '\n\n'.join(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{line}' for i,(a,b,line) in enumerate(script))+'\n'
def sheet(narration):
    assert count(''.join(s[2] for s in narration)) == count(srt(ZH))
    return srt(ZH)
if __name__=='__main__':
    p=Path(__file__).resolve().parent/'01_归潮/归潮.srt'
    assert count(p.read_text('utf-8-sig'))==count(srt(ZH))
    p.write_text(srt(ZH),encoding='utf-8-sig')
    print(len(ZH),'captions',len(count(srt(ZH))),'characters')
