import sys, re, zlib
d = open(sys.argv[1], 'rb').read()
out = []
for m in re.finditer(rb'stream\r?\n', d):
    s = m.end(); e = d.find(b'endstream', s)
    if e < 0: e = len(d)
    chunk = d[s:e]
    try: t = zlib.decompressobj().decompress(chunk)
    except Exception: continue
    if b'Tj' not in t and b'TJ' not in t: continue
    parts = []
    for tm in re.finditer(rb'\[(.*?)\]\s*TJ|\((.*?)(?<!\\)\)\s*Tj|(T\*|Td|TD|ET)', t, re.S):
        if tm.group(1) is not None:
            parts.append(b''.join(re.findall(rb'\((.*?)(?<!\\)\)', tm.group(1), re.S)))
        elif tm.group(2) is not None:
            parts.append(tm.group(2))
        else:
            parts.append(b' ')
    txt = b''.join(parts).decode('latin-1')
    if txt.strip(): out.append(re.sub(r'\s+', ' ', txt))
print('\n'.join(out))
