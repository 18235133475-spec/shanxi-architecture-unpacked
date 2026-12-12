"""Run within the existing V4 file, from Blender's Python workspace. A linked scene holds the temporary camera. Does not save or rebuild the source."""
from pathlib import Path
import bpy,time,traceback,shutil,json,math
from mathutils import Vector
from collections import deque
root=Path(__file__).resolve().parents[1];folder=root/'work';log=folder/'flight.log'
def write(*words):
    with log.open('a') as f:print(time.strftime('%H:%M:%S'),*words,file=f,flush=True)
def start():
    original=bpy.context.scene
    assert original.name=='佛宫寺 · 释迦塔' and original.get('TS1056')==1
    frame=original.frame_current
    assert not bpy.app.is_job_running('RENDER')
    zctrl=next(o for o in original.objects if o.name.startswith('总控 A5 '))
    pr=bpy.context.preferences.addons['cycles'].preferences
    old=pr.compute_device_type;pr.compute_device_type='METAL';pr.refresh_devices()
    flags=[(a,a.use) for a in pr.devices]
    for a in pr.devices:a.use=(a.type=='METAL')
    sc=original.copy(); sc.name='第六版_过檐试镜'
    win=bpy.context.window; win.scene=sc
    cam=bpy.data.cameras.new('过檐');ob=bpy.data.objects.new('过檐',cam);sc.collection.objects.link(ob);sc.camera=ob
    cam.sensor_fit='HORIZONTAL';cam.sensor_width=24;cam.clip_start=.025;cam.clip_end=1500
    sc.render.engine='CYCLES';sc.cycles.device='GPU';sc.render.use_persistent_data=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.compression=68
    sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=True
    sc.cycles.use_animated_seed=False; sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2
    started=time.time();que=deque();key=None
    def finish():
        for a,flag in flags:a.use=flag
        pr.compute_device_type=old
        sc.render.use_persistent_data=False
        win.scene=original; bpy.data.scenes.remove(sc)
        bpy.data.objects.remove(ob,do_unlink=True);bpy.data.cameras.remove(cam)
        original.frame_set(frame);bpy.context.view_layer.update()
        write('camera closed')
    def one():
        nonlocal key
        try:
            if not que:
                if (folder/'finish').exists() or time.time()-started>2700:finish();return None
                cfg=folder/'camera.queue'
                if not cfg.exists():return .8
                data=json.loads(cfg.read_text());track=json.loads((folder/'path.json').read_text())
                cfg.unlink()
                width=data['w'];n=data['samples']
                sc.render.resolution_percentage=100;sc.render.resolution_x=width;sc.render.resolution_y=width*16//9
                sc.cycles.samples=n;sc.cycles.adaptive_min_samples=min(n,4)
                for name in data['names']:
                    dst=folder/data['folder']/(name+'.png')
                    if not dst.exists():que.append((dst,track[name]))
                write('batch',len(que),width,n)
                return .1
            if win.scene!=sc or shutil.disk_usage(folder).free<1300*1024**2 or (folder/'finish').exists():finish();return None
            dst,key=que.popleft()
            tt=time.monotonic()
            s=key['s']
            if s>=.99999:sc.frame_set(313)
            elif s<=.00001:sc.frame_set(312)
            else:sc.frame_set(312,subframe=s)
            zoff=zctrl.location.z
            x,y,z,yaw,pitch,lens,dy,dx,tilt=key['pose']
            a=math.radians(yaw);b=math.radians(pitch)
            di=Vector((math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)))
            ob.location=(x,y,z+zoff)
            ob.rotation_euler=di.to_track_quat('-Z','Y').to_euler();ob.rotation_euler.rotate_axis('Z',tilt)
            cam.lens=lens;cam.shift_x=dx;cam.shift_y=dy
            focus=max(1.4,(-y-9.65) if y<-11 else 1.65)
            cam.dof.use_dof=True;cam.dof.focus_distance=focus+(2.7-focus)*max(0,min(1,(key['d']-54)/18));cam.dof.aperture_fstop=4.7 if y<-9 else 3.2
            if key['d']>64:
                a=(key['d']-64)/8
                cam.dof.focus_distance=cam.dof.focus_distance*(1-a)+(2.98 if not key['side'] else 2.69)*a
            sc.camera=ob;sc.render.use_motion_blur=False;sc.render.film_transparent=key['d']<45
            sc.view_settings.exposure=.53-.12*s
            sc.render.filepath=str(dst)
            sc.view_layers[0].update()
            if not 'FINISHED' in bpy.ops.render.render(write_still=True,scene=sc.name):raise RuntimeError('render cancelled')
            write(dst.name,round(time.monotonic()-tt,2),'z',round(zoff,3),'size',dst.stat().st_size,'left',len(que))
            if not que:write('batch finished')
            return .07
        except:
            write(traceback.format_exc());finish();return None
    bpy.app.timers.register(one,first_interval=.25)
    write('start',sc.name,[(a.name,a.use) for a in pr.devices])
try:start()
except:write(traceback.format_exc())
