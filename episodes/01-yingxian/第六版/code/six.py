from sequence5 import *
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw,ImageFilter,ImageOps,ImageEnhance,ImageChops
import numpy as np
import sys,math,av,os,json,time
V5=ROOT.parent/'第五版'
SOURCE=V5/'results'/CLEAN.name
MAIN=B/'应县木塔_拆解山西古建_第六版.mp4'
CLEAN=B/'应县木塔_第六版_无字版.mp4'
SRT=B/'应县木塔_第六版_可编辑字幕.srt'
N=1920
def vt(t):
    if t<26.5:return t
    if t<29.5:return None
    if t<37.5:return t-3
    if t<39.5:return None
    if t<74.5:return t-5
    return None

class Pictures:
    def __init__(self,path=SOURCE):
        self.reader=av.open(str(path));self.v=self.reader.streams.video[0]
        self.v.thread_type='FRAME';self.v.codec_context.thread_count=3
        self.out=None;self.index=-20;self.image=None
        self.get=lru_cache(12)(self.get)
    def get(self,i):
        if self.out is None or i<=self.index or i>self.index+41:
            self.reader.seek(int(i/24/self.v.time_base+.000001),stream=self.v)
            self.out=self.reader.decode(self.v)
        for p in self.out:
            self.index=round(p.time*24)
            if self.index==i:return p.reformat(format='rgb24',src_colorspace='ITU709').to_image()
            assert self.index<i,(i,self.index)
        raise ValueError(i)

def crop(im,z,x=540,y=960):
    if z<=1.000001:return im
    w,h=im.size
    x0=x*(1-1/z)*w/1080;y0=y*(1-1/z)*h/1920
    return im.resize(im.size,Image.Resampling.LANCZOS,(x0,y0,x0+w/z,y0+h/z))
