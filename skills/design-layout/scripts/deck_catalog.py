#!/usr/bin/env python3
"""Select presentation references from Deck.Gallery's official public metadata API.
Queries and user files are never sent to the service. Results are links, not assets.
"""
import argparse, json, os, re, sys, tempfile, time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler

URL = 'https://www.deck.gallery/api/catalog/decks.json'
MAX_BYTES = 4 * 1024 * 1024
TTL = 3600
CATEGORIES = ('pitch','guideline','report','portfolio','marketing','talks','sales','strategy','proposal','other')
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise HTTPError(req.full_url, code, 'Unexpected redirect', headers, fp)

def safe_url(value):
    if not isinstance(value, str) or len(value) > 400:
        return False
    p = urlsplit(value)
    return p.scheme == 'https' and p.netloc in ('www.deck.gallery','deck.gallery') and bool(re.fullmatch(r'/[a-z0-9-]+/?', p.path)) and not p.query and not p.fragment

def text(value, limit):
    return ' '.join(value.split())[:limit] if isinstance(value,str) else ''

def sanitize(raw):
    if not isinstance(raw,list) or len(raw)>5000: raise ValueError('Unexpected catalog format')
    records=[]; seen=set()
    for item in raw:
        if not isinstance(item,dict) or item.get('kind')!='reference' or not safe_url(item.get('url')): continue
        title=text(item.get('title'),200); url=item['url']; count=item.get('slide_count'); categories=item.get('categories',[])
        if not title or url in seen or not isinstance(categories,list):continue
        seen.add(url)
        records.append({'title':title,'url':url,'categories':[c for c in categories if c in CATEGORIES],
                        'slide_count':count if type(count)==int and 0<count<10000 else None,
                        'description':text(item.get('description'),1200),'kind':'reference'})
    if not records:raise ValueError('Catalog contains no valid references')
    return records

def cache_dir():
    base=os.environ.get('XDG_CACHE_HOME')
    if base: return Path(base)/'hungry-bot-slop'/'deck-gallery'
    return (Path.home()/'Library'/'Caches' if sys.platform=='darwin' else Path.home()/'.cache')/'hungry-bot-slop'/'deck-gallery'

def cached_fetch(directory):
    # API documentation requires caching for at least an hour. Keep metadata in the
    # user's own cache, not in the plugin package or a project repo.
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    path=directory/'catalog.json'; backoff=directory/'retry-after.txt'
    now=time.time(); previous=None
    try:
        previous=sanitize(json.loads(path.read_text()))
        if now-path.stat().st_mtime<TTL: return previous,'cached'
    except (OSError,ValueError,TypeError): pass
    try:
        if float(backoff.read_text())>now:
            if previous: return previous,'stale-cache-rate-limit'
            raise RuntimeError('Catalog temporarily rate limited; try later.')
    except (OSError,ValueError): pass
    try:
        req=Request(URL,headers={'Accept':'application/json','User-Agent':'Hungry-BOT-slop reference lookup/2.2.2'})
        with build_opener(NoRedirect).open(req,timeout=12) as res:
            raw=res.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES: raise ValueError('Catalog too large')
        records=sanitize(json.loads(raw))
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=directory,delete=False) as f:
            json.dump(records,f,ensure_ascii=False); temp=Path(f.name)
        temp.replace(path)
        return records,'live'
    except HTTPError as e:
        if e.code==429:
            retry=e.headers.get('Retry-After','3600')
            try:delay=max(3600,int(retry))
            except ValueError:
                from email.utils import parsedate_to_datetime
                try: delay=max(3600,int(parsedate_to_datetime(retry).timestamp()-now))
                except (ValueError,TypeError,OverflowError): delay=3600
            backoff.write_text(str(now+delay))
        if previous:return previous,'stale-cache-http-error'
        raise RuntimeError(f'Catalog unavailable (HTTP {e.code}); use ordinary public source lookup instead.') from None
    except (URLError,OSError,ValueError,TimeoutError) as e:
        if previous:return previous,'stale-cache-error'
        raise RuntimeError('Catalog unavailable; use ordinary public source lookup instead.') from None

def search(records,query='',categories=(),limit=6):
    terms=set(re.findall(r'[^\W_]+',query.casefold(),re.UNICODE)); ranked=[]
    for i,item in enumerate(records):
        if categories and not set(categories).intersection(item['categories']):continue
        title=set(re.findall(r'[^\W_]+',item['title'].casefold(),re.UNICODE))
        desc=set(re.findall(r'[^\W_]+',item['description'].casefold(),re.UNICODE))
        score=4*len(terms&title)+len(terms&desc)+2*len(terms&set(item['categories']))
        if terms and not score:continue
        ranked.append((score,-i,item))
    ranked.sort(reverse=True,key=lambda x:(x[0],x[1]))
    # Return only the minimal reference metadata; descriptions/cover images are not output.
    return [{k:x[2][k] for k in ('title','url','categories','slide_count')} for x in ranked[:max(1,min(limit,10))]]

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--query',default='',help='Generic English keywords; filtered locally')
    parser.add_argument('--category',action='append',choices=CATEGORIES,default=[])
    parser.add_argument('--limit',type=int,default=6)
    parser.add_argument('--local-catalog',type=Path,help='Local metadata fixture or previously acquired API response; no network')
    args=parser.parse_args(argv)
    if not args.query.strip() and not args.category:parser.error('Supply a query or category')
    if len(args.query)>300:parser.error('Use a few concise keywords, not a full brief')
    try:
        if args.local_catalog:records=sanitize(json.loads(args.local_catalog.read_text())); source='local-fixture'
        else:records,source=cached_fetch(cache_dir())
        print(json.dumps({'source':source,'api':URL,'matches':search(records,args.query,args.category,args.limit),'note':'Metadata links only. Verify creator and actual public slides before visual claims.'},ensure_ascii=False,indent=2))
    except (OSError,ValueError,RuntimeError) as e:
        print(str(e),file=sys.stderr);return 1
    return 0
if __name__=='__main__':raise SystemExit(main())
