import struct,zlib,json,re,base64,sys
def rd(p):
    b=open(p,'rb').read(); i=8; z=b''
    while i<len(b):
        l,=struct.unpack('>I',b[i:i+4]); ty=b[i+4:i+8]
        if ty==b'IDAT': z+=b[i+8:i+8+l]
        if ty==b'IHDR': W,H=struct.unpack('>II',b[i+8:i+16])
        i+=12+l
    r=zlib.decompress(z); return bytearray(b''.join(r[k*(W+1)+1:(k+1)*(W+1)] for k in range(H)))
def wr(p,d,W=1024):
    H=-(-len(d)//W); d=bytes(d)+b'\0'*(H*W-len(d)); raw=b''.join(b'\0'+d[k*W:(k+1)*W] for k in range(H)); ch=lambda t,x: struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x))
    open(p,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W,H,8,0,0,0,0))+ch(b'IDAT',zlib.compress(raw,0))+ch(b'IEND',b''))
