"""70 s / 24 fps. The edit uses only the completed V4 exposures. All source numbers are 1-based."""
from pathlib import Path
import math
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'results'
BASE=ROOT.parent/'第四版'
WORK=ROOT/'work'
CLEAN=B/'应县木塔_第五版_70秒无字版.mp4'
MAIN=B/'应县木塔_六道檐几层塔_第五版.mp4'
SRT=B/'应县木塔_第五版_可编辑字幕.srt'
FPS=24
N=70*FPS
def ease(a,b,x):
    p=max(0.,min(1.,(x-a)/(b-a)))
    return p*p*(3.-2.*p)
def lerp(a,b,t):return (1.-t)*a+t*b
def retime(t,*ps):
    if t<=ps[0][0]:return ps[0][1]
    for (a,x),(b,y) in zip(ps,ps[1:]):
        if t<=b:return lerp(x,y,(t-a)/(b-a))
    return ps[-1][1]

def framing(t):
    # f, zoom, pivot. Pixel locations refer to the untransformed 1080 x 1920 field.
    if t<2.5:return 1+43*t/(59/24),1.,540,960
    if t<13:
        f=45+51*(t-2.5)/10.5
        k=ease(5.66,6.96,t)*(1-ease(8.92,10.30,t))
        return f,1+.342*k,528,1876
    if t<23:
        f=retime(t,(13,97),(18.25,223),(23,235))
        return f,1+.046*ease(18,23,t),540,1190
    if t<26.5:
        return min(312,235+(t-23)*24),1+.046+.115*ease(23.75,26.6,t),540,80
    if t<34.5:
        f=retime(t,(26.5,313),(27.5,329),(28.8,342),(30.3,351),(31.75,362),(33.25,393),(34.5,420))
        return f,1+.067*ease(26.5,31.9,t)*(1-ease(32,34.5,t)),1046,1230
    if t<38:
        p=ease(34.5,38.45,t)
        return 312,1.16+.356*p,543,125-100*p
    if t<50.5:
        f=retime(t,(38,505),(39.5,517),(42.5,571),(43.5,580),(46.5,593),(49.5,600))
        a=ease(42.98,46.12,t);b=ease(48.15,50.78,t)
        return f,1+.20*a+.475*b,536-111*b,1560-85*a-50*b
    if t<59.5:
        f=retime(t,(50.5,601),(52.5,612),(54.25,626),(55.25,634),(56.5,641),(57.5,651),(58.75,671),(59.5,672))
        return f,1.115+.05*ease(50.5,53,t)-.132*ease(55.3,59.5,t),493,1456
    if t<62:
        return 514-9*(t-59.5)/2.5,1.20-.185*ease(59.4,62.3,t),530,980
    if t<66.5:
        return min(768,673+max(0.,(t-62.47)*24)),1+.036*(1-ease(62.,63.8,t)),540,980
    return 421+(t-66.5)*24,1.,540,960

def location(f,z,x,y,raw):
    return x+(raw[0]-x)*z,y+(raw[1]-y)*z
