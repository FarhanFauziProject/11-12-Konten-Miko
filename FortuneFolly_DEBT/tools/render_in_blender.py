# Executed by installed Blender. No third party packages.
import bpy,sys,json,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import png_ok
job=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text(encoding='utf-8'));p=job['profile'];s=bpy.context.scene
if s.camera is None:raise RuntimeError('No active camera')
if p['engine']=='EEVEE':
 ids=[x.identifier for x in s.render.bl_rna.properties['engine'].enum_items]
 s.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in ids else 'BLENDER_EEVEE'
 if hasattr(s,'eevee') and hasattr(s.eevee,'taa_render_samples'):s.eevee.taa_render_samples=p['samples']
 if 'shadow_pool_size' in p:s.eevee.shadow_pool_size=p['shadow_pool_size'];print('SHADOW_POOL',s.eevee.shadow_pool_size,flush=True)
elif p['engine']=='CYCLES':
 s.render.engine='CYCLES';s.cycles.samples=p['samples'];s.cycles.use_denoising=True
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type=p['device'];prefs.refresh_devices() if hasattr(prefs,'refresh_devices') else prefs.get_devices()
 matches=[d for d in prefs.devices if d.type==p['device']]
 if not matches:raise RuntimeError('Requested GPU backend not found: '+p['device'])
 for d in prefs.devices:d.use=d in matches
 s.cycles.device='GPU';print('GPU_DEVICES',[(d.name,d.type,d.use) for d in prefs.devices],flush=True)
else:raise RuntimeError('Unknown engine')
s.render.resolution_x=p['width'];s.render.resolution_y=p['height'];s.render.resolution_percentage=100;s.render.fps=p['fps'];s.render.fps_base=1.0
s.render.image_settings.file_format='PNG';s.render.use_file_extension=True
out=Path(job['out']);out.mkdir(parents=True,exist_ok=True)
for f in range(job['start'],job['end']+1):
 dest=out/f'{f:06d}.png'
 if png_ok(dest,p['width'],p['height']):print('SKIP',f,flush=True);continue
 tmp=out/f'{f:06d}.partial.png';tmp.unlink(missing_ok=True);s.frame_set(f);s.render.filepath=str(tmp);t=time.monotonic();bpy.ops.render.render(write_still=True)
 if not png_ok(tmp,p['width'],p['height']):raise RuntimeError('Invalid PNG '+str(tmp))
 os.replace(tmp,dest);print('FRAME',f,'SECONDS',round(time.monotonic()-t,3),flush=True)
