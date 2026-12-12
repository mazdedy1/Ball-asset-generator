import struct, sys
def lz4_block(src, usize):
    out = bytearray(); i = 0; n = len(src)
    while i < n:
        t = src[i]; i += 1
        ll = t >> 4
        if ll == 15:
            while True:
                b = src[i]; i += 1; ll += b
                if b != 255: break
        out += src[i:i+ll]; i += ll
        if i >= n: break
        off = src[i] | (src[i+1] << 8); i += 2
        ml = t & 15
        if ml == 15:
            while True:
                b = src[i]; i += 1; ml += b
                if b != 255: break
        ml += 4
        for _ in range(ml): out.append(out[-off])
    return bytes(out)

def deint32(buf, off, n):
    vals = []
    for k in range(n):
        v = (buf[off+k] << 24) | (buf[off+n+k] << 16) | (buf[off+2*n+k] << 8) | buf[off+3*n+k]
        vals.append(v)
    return vals
def unzig(v): return (v >> 1) ^ -(v & 1)
def refs(buf, off, n):
    out = []; acc = 0
    for v in deint32(buf, off, n):
        acc += unzig(v); out.append(acc)
    return out

class Inst:
    __slots__ = ("ref","cls","name","parent","children","props")
    def __init__(s, ref, cls): s.ref=ref; s.cls=cls; s.name=None; s.parent=None; s.children=[]; s.props={}
    def path(s):
        p=[]; c=s
        while c: p.append(c.name or c.cls); c=c.parent
        return "/".join(reversed(p))

def load(path, want_props=()):
    d = open(path, "rb").read()
    assert d[:8] == b"<roblox!"
    ncls, ninst = struct.unpack("<ii", d[16:24])
    pos = 32; classes = {}; insts = {}; roots = []
    while pos < len(d):
        name = d[pos:pos+4]; cl, ul, _ = struct.unpack("<III", d[pos+4:pos+16]); pos += 16
        if cl: data = lz4_block(d[pos:pos+cl], ul); pos += cl
        else: data = d[pos:pos+ul]; pos += ul
        if name == b"INST":
            cid, = struct.unpack("<i", data[:4]); l, = struct.unpack("<I", data[4:8])
            cname = data[8:8+l].decode(); p = 8 + l; svc = data[p]; p += 1
            cnt, = struct.unpack("<i", data[p:p+4]); p += 4
            rs = refs(data, p, cnt)
            classes[cid] = (cname, rs)
            for r in rs: insts[r] = Inst(r, cname)
        elif name == b"PROP":
            cid, = struct.unpack("<i", data[:4]); l, = struct.unpack("<I", data[4:8])
            pname = data[8:8+l].decode(); typ = data[8+l]; p = 9 + l
            cname, rs = classes[cid]
            if pname == "Name" and typ == 1:
                for r in rs:
                    ln, = struct.unpack("<I", data[p:p+4]); p += 4
                    insts[r].name = data[p:p+ln].decode(errors="replace"); p += ln
            elif pname in want_props:
                n = len(rs)
                if typ == 2:   # bool
                    for k, r in enumerate(rs): insts[r].props[pname] = bool(data[p+k])
                elif typ == 3: # int32
                    for r, v in zip(rs, deint32(data, p, n)): insts[r].props[pname] = unzig(v)
                elif typ == 4: # float (rotated sign, interleaved)
                    for k, r in enumerate(rs):
                        v = (data[p+k] << 24) | (data[p+n+k] << 16) | (data[p+2*n+k] << 8) | data[p+3*n+k]
                        v = ((v >> 1) | (v << 31)) & 0xFFFFFFFF
                        insts[r].props[pname] = struct.unpack("<f", struct.pack("<I", v))[0]
                elif typ == 1:
                    for r in rs:
                        ln, = struct.unpack("<I", data[p:p+4]); p += 4
                        insts[r].props[pname] = data[p:p+ln].decode(errors="replace"); p += ln
                elif typ == 0x10:   # CFrame
                    ROT = {0x02:(1,0,0,0,1,0,0,0,1),0x03:(1,0,0,0,0,-1,0,1,0),0x05:(1,0,0,0,-1,0,0,0,-1),0x06:(1,0,0,0,0,1,0,-1,0),
                           0x07:(0,1,0,1,0,0,0,0,-1),0x09:(0,0,1,1,0,0,0,1,0),0x0a:(0,-1,0,1,0,0,0,0,1),0x0c:(0,0,-1,1,0,0,0,-1,0),
                           0x0d:(0,1,0,0,0,1,1,0,0),0x0e:(0,0,-1,0,1,0,1,0,0),0x10:(0,-1,0,0,0,-1,1,0,0),0x11:(0,0,1,0,-1,0,1,0,0),
                           0x14:(-1,0,0,0,1,0,0,0,-1),0x15:(-1,0,0,0,0,1,0,1,0),0x17:(-1,0,0,0,-1,0,0,0,1),0x18:(-1,0,0,0,0,-1,0,-1,0),
                           0x19:(0,1,0,-1,0,0,0,0,1),0x1b:(0,0,-1,-1,0,0,0,1,0),0x1c:(0,-1,0,-1,0,0,0,0,-1),0x1e:(0,0,1,-1,0,0,0,-1,0),
                           0x1f:(0,1,0,0,0,-1,-1,0,0),0x20:(0,0,1,0,1,0,-1,0,0),0x22:(0,-1,0,0,0,1,-1,0,0),0x23:(0,0,-1,0,-1,0,-1,0,0)}
                    rots = []; q = p
                    for _ in range(n):
                        rid = data[q]; q += 1
                        if rid == 0: rots.append(struct.unpack("<9f", data[q:q+36])); q += 36
                        else: rots.append(ROT[rid])
                    def fl(off):
                        out = []
                        for k in range(n):
                            v = (data[off+k] << 24) | (data[off+n+k] << 16) | (data[off+2*n+k] << 8) | data[off+3*n+k]
                            v = ((v >> 1) | (v << 31)) & 0xFFFFFFFF
                            out.append(struct.unpack("<f", struct.pack("<I", v))[0])
                        return out
                    xs, ys, zs = fl(q), fl(q+4*n), fl(q+8*n)
                    for k, r in enumerate(rs): insts[r].props[pname] = (rots[k], (xs[k], ys[k], zs[k]))
                elif typ == 0x0e or typ == 0x12:   # enum / token (uint32)
                    for r, v in zip(rs, deint32(data, p, n)): insts[r].props[pname] = v
        elif name == b"PRNT":
            cnt, = struct.unpack("<i", data[1:5])
            cs = refs(data, 5, cnt); ps = refs(data, 5 + 4*cnt, cnt)
            for c, pr in zip(cs, ps):
                if pr == -1: roots.append(insts[c])
                else: insts[c].parent = insts[pr]; insts[pr].children.append(insts[c])
        elif name == b"END\0": break
    return insts, roots

def dump(inst, depth=0, maxdepth=4, out=None):
    out = out if out is not None else []
    out.append("  " * depth + f"{inst.name} [{inst.cls}]")
    if depth < maxdepth:
        for c in inst.children: dump(c, depth+1, maxdepth, out)
    return out
