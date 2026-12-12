import argparse, json, shutil, subprocess
p=argparse.ArgumentParser();p.add_argument('--blender',default='blender');a=p.parse_args()
def probe(cmd):
 try:
  x=subprocess.run(cmd,capture_output=True,text=True,timeout=30);return {'returncode':x.returncode,'stdout':x.stdout,'stderr':x.stderr}
 except (OSError,subprocess.TimeoutExpired) as e:return {'error':str(e)}
print(json.dumps({'blender':probe([a.blender,'--version']),'nvidia':probe(['nvidia-smi','--query-gpu=name,driver_version,memory.total','--format=csv']),'ffmpeg':shutil.which('ffmpeg'),'note':'Detection is not proof of rendering on GPU.'},indent=2))
