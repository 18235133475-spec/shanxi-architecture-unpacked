"""寺前树池。按构图布置，位置和植被品种是推定值。"""
from random import Random
def add():
    from common import Batch
    import grove
    stand=grove.stand
    rng=Random(3070)
    U=rng.uniform
    b=Batch('中庭 · 寺前低树池','site')
    for s in (-1,1):
        # 第一树池在台明外侧，第二树池避免盖到寺前中轴条石。
        for a,top,bottom,w in [(34.9,-27.2,-62.5,6.8),(21.8,-38.1,-64.3,6.7)]:
            x=a*s
            y=(top+bottom)*.5
            d=top-bottom
            b.box((x,y,.029),(w,d,.108),'grass')
            for k in (-1,1):
                b.box((x+k*w*.5,y,.055),(.15,d+.16,.156),'stone2')
                b.box((x,y+k*d*.5,.055),(w,.15,.156),'stone2')
            if a>25:
                for i in range(6):
                    h=U(4.1,11.9)
                    stand.plant(x+U(-.77,.77), top-2.55-i*5.84+U(-.49,.41),
                        h,h*U(.36,.49),0,rng.choice((0,1,3,4)),.071)
            else:
                for j in range(4 if s>0 else 3):
                    h=U(4.1,8.1) if j else 7.8 if s>0 else 6.33
                    stand.plant(x+U(-1.45,1.84),top-2.4-j*6.+U(-.77,.74),h,h*U(.32,.53),0,rng.choice((0,1,2,3,4)),.078)
            for j in range(22):
                if rng.random()<.38:continue
                h=U(.38,1.09) if a>25 else U(.30,1.35)
                stand.plant(x+U(-1.54,1.54),bottom+1.15+j*(d-2.3)/21+U(-.68,.68),h,h*U(.8,1.32),1,rng.choice((0,1,4)),.085)
    stand.plant(30.7,-26.5,14.86,7.03,0,1,.065)
    stand.plant(27.7,-31.75,13.76,6.75,0,3,.073)
    stand.plant(-27.7,-26.,13.86,6.33,0,0,.073)
    b.finish()
