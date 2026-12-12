from kinetic import *
from image6 import *
def panel(values,k,m=4,w=232,source=None,film=None):
    p=Pictures(source) if source else Pictures()
    h=w*16//9
    o=Image.new('RGB',((w+3)*m,(h+19)*math.ceil(len(values)/m)),(22,22,21))
    for j,t in enumerate(values):
        i=round(t*24);v=vt(i/24)
        if source:im=p.get(i)
        elif film:im=film(i)
        else:
            im=p.get(round(v*24)).copy() if v is not None else finalview(t)
            im=graphic(im,i)
        x=(j%m)*(w+3);y=(j//m)*(h+19)
        o.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        ImageDraw.Draw(o).text((x+3,y+h),f'{t:.2f}',fill='#ece7d3',font_size=14)
    o.save(WORK/(k+'.jpg'),quality=95)
if __name__=='__main__':
    panel([.42,3.1,7.5,10.8,14.3,19.6,21.58,25.13,31.68,44.5,51.4,56.2,68.3,73.31,76.28,79.65],'type',w=217)
