"""Leave both caption tracks selectable, with neither track enabled by default.
FFmpeg MOV turns the first subtitle on even with -disposition:s:0 0.
Only operate on an unpublished output of this project, after validating its boxes.
"""
from struct import unpack,pack

def boxes(f,start,end):
    while start<end:
        assert end-start>=8
        f.seek(start)
        n,key=unpack('>I4s',f.read(8))
        off=8
        if n==1:
            n=unpack('>Q',f.read(8))[0];off=16
        if n==0:n=end-start
        assert off<=n<=end-start,(n,key)
        yield key,start+off,start+n
        start+=n

def layout(f):
    moov=next((a,b) for key,a,b in boxes(f,0,f.seek(0,2)) if key==b'moov')
    tracks=[]
    for key,a,b in boxes(f,*moov):
        if key!=b'trak':continue
        trak={k:(c,d) for k,c,d in boxes(f,a,b)}
        mdia={k:(c,d) for k,c,d in boxes(f,*trak[b'mdia'])}
        f.seek(mdia[b'hdlr'][0]+8)
        kind=f.read(4)
        pos=trak[b'tkhd'][0]+3
        f.seek(pos)
        flags=f.read(1)[0]
        f.seek(mdia[b'mdhd'][0])
        version=f.read(1)[0]
        loc=mdia[b'mdhd'][0]+(32 if version==1 else 20)
        assert loc+2<=mdia[b'mdhd'][1]
        f.seek(loc)
        language=unpack('>H',f.read(2))[0]
        tracks.append((kind,pos,flags,loc,language))
    return tracks

def selectable(path):
    with path.open('r+b') as f:
        tracks=layout(f)
        sub=[row for row in tracks if row[0] in (b'sbtl',b'subt',b'text')]
        assert len(sub)==2 and len(tracks) in (4,5),tracks
        assert tracks[0][0]==b'vide' and tracks[1][0]==b'soun'
        assert tracks[0][2]&1 and tracks[1][2]&1
        for kind,pos,flags,loc,language in sub:
            f.seek(pos);f.write(bytes([flags&254]))
        # Use ISO 639-2/T language codes on the Mandarin sound and caption tracks.
        for row,token in zip(tracks[1:],['zho']*(len(tracks)-2)+['eng']):
            kind,pos,flags,loc,language=row
            assert kind in (b'soun',b'text',b'subt',b'sbtl')
            packed=sum((ord(c)-96)<<sh for sh,c in zip((10,5,0),token))
            if language!=packed:
                f.seek(loc);f.write(pack('>H',packed))
        updated=layout(f)
        assert all((row[2]&1)==(i<2) for i,row in enumerate(updated))
        return updated
