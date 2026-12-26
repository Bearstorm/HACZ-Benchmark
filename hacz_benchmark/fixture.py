"""Deterministic synthetic Ethernet/IPv4/UDP PCAP; never transmits packets."""
import struct
import pathlib

def checksum(data):
    if len(data)%2: data += b"\0"
    n=sum(struct.unpack("!%dH"%(len(data)//2),data))
    while n>>16: n=(n&65535)+(n>>16)
    return (~n)&65535

def generate(path, count=100000, payload_size=512):
    if not 1<=count<=1000000 or not 1<=payload_size<=1400:
        raise ValueError("fixture bounds")
    payload=b"A"*payload_size
    with pathlib.Path(path).open("wb") as f:
        f.write(struct.pack("<IHHIIII",0xa1b2c3d4,2,4,0,0,65535,1))
        for i in range(count):
            src=bytes([192,0,2,1+i%250])
            dst=bytes([198,51,100,1+(i//250)%250])
            ip=struct.pack("!BBHHHBBH4s4s",69,0,28+len(payload),i%65536,0,64,17,0,src,dst)
            ip=ip[:10]+struct.pack("!H",checksum(ip))+ip[12:]
            udp=struct.pack("!HHHH",1024+i%50000,8080,8+len(payload),0)
            frame=bytes.fromhex("0200000000020200000000010800")+ip+udp+payload
            f.write(struct.pack("<IIII",1700000000+i//100000,i%100000*10,len(frame),len(frame)))
            f.write(frame)
    return count, count*(42+payload_size)
