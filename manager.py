import os, json, urllib.request as web, subprocess, xml.etree.ElementTree as ET
from pathlib import Path
env=os.environ
def report(msg):
    with open(env['GITHUB_STEP_SUMMARY'],'a') as f:print(msg,file=f)
def insights():
    if not (env.get('IG_ID') and env.get('IG_TOKEN')):
        report('Insights unavailable. No connected account credentials.')
        return
    def graph(path):
        req=web.Request('https://graph.facebook.com/'+path,headers={'Authorization':'Bearer '+env['IG_TOKEN']})
        return json.load(web.urlopen(req,timeout=12))['data']
    rows=[]
    for post in graph(env['IG_ID']+'/media?fields=id,media_product_type&limit=15'):
        if post.get('media_product_type')!='REELS':continue
        metrics=graph(post['id']+'/insights?metric=reach,shares,saved,ig_reels_avg_watch_time')
        m={m['name']:m['values'][0]['value'] for m in metrics if m.get('values')}
        if m.get('reach',0)>=100:
            rows.append(((m['shares']+m['saved'])/m['reach'],post['id'],m.get('ig_reels_avg_watch_time')))
    if rows:
        rate,post,ms=max(rows)
        report(f'Inspect Reel {post} for the next opening. Highest combined shares and saves per reach {rate:.2%}, average watch {ms} ms. Lifetime comparison only.')
    else:report('Insufficient Reel reach for comparison.')
def trends():
    feed=ET.parse(web.urlopen('https://trends.google.com/trending/rss?geo=IN',timeout=10))
    hits=[n.text for n in feed.findall('.//item/title') if any(w in (n.text or '').lower() for w in ('roblox','mystery','horror','train','gaming'))]
    report('Related India search topics: '+(', '.join(hits) or 'none today'))
def choose():
    style=env.get('STYLE') or 'block'
    part=int(env.get('PART') or 1)
    if env['GITHUB_EVENT_NAME']=='schedule':
        runs=json.loads(subprocess.check_output(['gh','api','--paginate','--slurp','repos/{owner}/{repo}/actions/workflows/studio.yml/runs?event=schedule&status=success&per_page=100']))
        part=1+sum(len(page['workflow_runs']) for page in runs)
    if part>3:
        report('Series complete. Add new stories before scheduling more renders.')
        return
    if part<1 or style not in ('town','block'):raise ValueError('invalid episode')
    with open(env['GITHUB_OUTPUT'],'a') as f:print(f'part={part}\nstyle={style}',file=f)
    for check in [trends,insights]:
        try:check()
        except Exception as e:report(f'{check.__name__} unavailable ({type(e).__name__})')
if __name__=='__main__':choose()
