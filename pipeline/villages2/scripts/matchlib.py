import re, json, collections, difflib
def norm(s):
    s = (s or "").lower()
    s = re.sub(r'\(.*?\)', ' ', s)
    s = re.sub(r'[^a-z]', '', s)
    for a, b in [('aa','a'),('ee','i'),('oo','u'),('w','v'),('th','t'),('dh','d'),('bh','b'),('kh','k'),('gh','g'),('sh','s'),('ph','p'),('ch','c'),('y','i'),('z','j')]:
        s = s.replace(a, b)
    return re.sub(r'(.)\1+', r'\1', s)
dist_alias = {'bagalkot':'bagalkote','bangalore':'bengaluruurban','bengaluru':'bengaluruurban','bangalorerural':'bengalururural','ramanagara':'bengalurusouth','ramanagar':'bengalurusouth','gulbarga':'kalaburagi','bijapur':'vijayapura','vijaypura':'vijayapura','bellary':'ballari','belgaum':'belagavi','mysore':'mysuru','shimoga':'shivamogga','tumkur':'tumakuru','chikmagalur':'chikkamagaluru','chikkaballapur':'chikkaballapura','chamarajnagar':'chamarajanagar','chamarajanagara':'chamarajanagar','davangere':'davanagere','chikkamagalur':'chikkamagaluru'}
def nd(s):
    k = re.sub(r'\(.*?\)', '', (s or '').lower()); k = re.sub(r'[^a-z]', '', k)
    return norm(dist_alias.get(k, k))
class Matcher:
    def __init__(self, gpfile):
        self.gps = json.load(open(gpfile))["gps"]
        self.by_blk = collections.defaultdict(list); self.by_dist = collections.defaultdict(list)
        self.by_d = collections.defaultdict(list)
        for g in self.gps:
            lgd, name, dist, blk = g[0], g[1], g[2], g[3]
            self.by_blk[(nd(dist), norm(blk), norm(name))].append(lgd)
            self.by_blk[('*', norm(blk), norm(name))].append(lgd)
            self.by_dist[(nd(dist), norm(name))].append(lgd)
            self.by_d[nd(dist)].append(g)
        self.cache = {}
    def match(self, d, b, p):
        k = (nd(d), norm(b), norm(p))
        if k in self.cache: return self.cache[k]
        for key, m in [(k, 'block'), (('*', k[1], k[2]), 'block_any_district'), ((k[0], k[2]), 'district')]:
            c = (self.by_dist if m == 'district' else self.by_blk).get(key)
            if c and len(c) == 1:
                self.cache[k] = (c[0], m); return self.cache[k]
        r = self.fuzzy(d, b, p)
        if r[0] is None: r = self.fuzzy(d, b, p, blk=False)
        self.cache[k] = r; return r
    def fuzzy(self, d, b, p, blk=True):
        pool = self.by_d.get(nd(d)) or self.gps
        nb, np_ = norm(b), norm(p)
        best = []
        for g in pool:
            if blk and difflib.SequenceMatcher(None, nb, norm(g[3])).ratio() < 0.75: continue
            ng = norm(g[1])
            if not ng or not np_ or ng[0] != np_[0]: continue
            best.append((difflib.SequenceMatcher(None, np_, ng).ratio(), g[0]))
        best.sort(reverse=True)
        if best and best[0][0] >= (0.86 if blk else 0.92) and (len(best) == 1 or best[0][0] - best[1][0] >= 0.08):
            return (best[0][1], 'fuzzy' if blk else 'fuzzy_district')
        return (None, None)
