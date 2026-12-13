import argparse,subprocess,sys,json
from common import ROOT,local,load,dump,sha,png_ok

def run():
 p=argparse.ArgumentParser();p.add_argument('--jobs',required=True);p.add_argument('--profile',choices=['preview','final'],required=True);p.add_argument('--blender',default='blender');p.add_argument('--execute',action='store_true');a=p.parse_args()
 mp=local(a.jobs);manifest=load(mp);profiles=local('config/render_profiles.json');profile=load(profiles)[a.profile];worker=local('tools/render_in_blender.py');common=local('tools/common.py');registry=load(local('locks/approvals.json'))['gates']
 diagnostic=manifest.get('diagnostic') is True
 if diagnostic and (mp!=local('config/smoke_jobs.json') or a.profile!='preview' or manifest['jobs']!=[{'id':'SMOKE','blend':'work/smoke.blend','start':1,'end':3,'output':'work/smoke_render/v001','dependencies':[]}]):raise ValueError('Only exact smoke diagnostic is allowed')
 def key(path):return path.relative_to(ROOT).as_posix()
 def gate(g,required):
  approved=registry.get(g,{}).get('files',{})
  if not approved or any(k not in approved for k in required):raise ValueError(g+' approval missing required file hashes')
  for k,v in approved.items():
   if sha(local(k))!=v:raise ValueError(g+' stale approval: '+k)
 for j in manifest['jobs']:
  if type(j['start']) is not int or type(j['end']) is not int or not (1<=j['start']<=j['end']):raise ValueError('Invalid frame range')
  blend=local(j['blend']);deps=[local(x) for x in j['dependencies']];out=local(j['output'])/a.profile
  print(j['id'],blend,j['start'],j['end'],out,flush=True)
  if not a.execute:continue
  files=[mp,profiles,worker,common,blend]+deps;hashes={key(x):sha(x) for x in files}
  if not diagnostic:
   if a.profile=='preview':gate('G07',hashes)
   else:gate('G10',[key(blend)]+[key(x) for x in deps]);gate('G12',hashes)
  stamp={'inputs':hashes,'job':j,'profile':profile};out.mkdir(parents=True,exist_ok=True);stampfile=out/'inputs.json'
  if stampfile.exists() and load(stampfile)!=stamp:raise ValueError('Inputs changed: use new output version '+str(out))
  if not stampfile.exists() and list(out.glob('*.png')):raise ValueError('Existing frames have no input fingerprint')
  dump(stampfile,stamp);jobfile=out/'render_job.json';dump(jobfile,{'profile':profile,'out':str(out),'start':j['start'],'end':j['end']})
  cmd=[a.blender,'-b',str(blend),'--python-exit-code','1','--python',str(worker),'--',str(jobfile)]
  with open(out/'render.log','a',encoding='utf-8',newline='\n') as log:
   proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
   for line in proc.stdout:print(line,end='',flush=True);log.write(line);log.flush()
   if proc.wait()!=0:raise RuntimeError('Blender failed: '+j['id'])
  missing=[f for f in range(j['start'],j['end']+1) if not png_ok(out/f'{f:06d}.png',profile['width'],profile['height'])]
  if missing:raise RuntimeError('Missing/invalid frames '+str(missing[:20]))
  if any(sha(local(k))!=v for k,v in hashes.items()):raise RuntimeError('Inputs changed during render; discard this output version')
  print('COMPLETE',j['id'])
if __name__=='__main__':run()
