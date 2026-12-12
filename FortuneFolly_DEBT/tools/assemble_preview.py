# Encode one verified shot, not a full film or audio mix.
import argparse,subprocess
from pathlib import Path
from common import local,png_ok
p=argparse.ArgumentParser();p.add_argument('directory');p.add_argument('--start',type=int,default=1);p.add_argument('--end',type=int,required=True);p.add_argument('--fps',type=int,default=30);p.add_argument('--ffmpeg',default='ffmpeg');a=p.parse_args();d=local(a.directory)
if a.end<a.start or a.fps<1:raise ValueError('Invalid range/fps')
if any(not png_ok(d/f'{i:06d}.png') for i in range(a.start,a.end+1)):raise RuntimeError('Missing/corrupt frames')
subprocess.run([a.ffmpeg,'-n','-framerate',str(a.fps),'-start_number',str(a.start),'-i',str(d/'%06d.png'),'-frames:v',str(a.end-a.start+1),'-c:v','libx264','-pix_fmt','yuv420p',str(d/'preview.mp4')],check=True)
