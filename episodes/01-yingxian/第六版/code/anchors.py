"""1-based Blender frames, manually corrected against 1080x1920 images in 第四版/render."""
def points(frames,values):return dict(zip(frames,values))
A=[313,340,370,395,420]; T=[313,325,340,355,370]; D=[505,530,551,577,591,600]; P=[601,609,617,621,626,630,633,635,639,644,650,655]
anchors={
'post':points(A,[(1037,974),(984,1013),(868,1080),(752,1134),(676,1168)]),
'beam':points(A,[(659,593),(585,583),(456,562),(363,545),(326,538)]),
'brace':points(A,[(636,934),(557,963),(414,1017),(308,1065),(264,1101)]),
'joint':points(A,[(973,763),(918,782),(804,818),(697,851),(629,874)]),
'triL':points(T,[(658,1340),(623,1361),(555,1399),(455,1448),(325,1503)]),
'triT':points(T,[(998,799),(978,806),(938,820),(883,839),(811,860)]),
'triR':points(T,[(1025,1447),(1008,1477),(976,1530),(927,1597),(860,1669)]),
'ludou':points(D,[(575,1187),(569,1238),(560,1337),(556,1450),(551,1495),(551,1504)]),
'nidaogong':points(D,[(628,1015),(619,1036),(612,1063),(604,1103),(603,1123),(600,1135)]),
'sandou':points(D,[(734,743),(714,731),(680,690),(662,615),(652,605),(647,610)]),
'huagong':points(D,[(436,1008),(431,1019),(428,1043),(423,1050),(421,1061),(420,1068)]),
'pin':points(D[2:],[(446,1142),(436,1204),(434,1225),(433,1235)]),
'pinClose':points(P,[(507,y) for y in [1004,1027,1060,1084,1119,1151,1181,1200,1235,1268,1330,1371]]),
'hole':points(P[:7],[(509,y) for y in [1147,1174,1208,1228,1257,1284,1306]])
}
def xy(name,f):
    t=anchors[name]
    if f<min(t) or f>max(t):return None
    l=max(k for k in t if k<=f); r=min(k for k in t if k>=f)
    if l==r:return t[l]
    return tuple(round((b-a)*(f-l)/(r-l)+a) for a,b in zip(t[l],t[r]))
if __name__=='__main__':
    from PIL import Image,ImageDraw
    from pathlib import Path
    root=Path(__file__).resolve().parents[2]
    fs=[313,330,342,355,370,405,505,530,551,577,591,600,601,610,622,630,639,650]
    page=Image.new('RGB',(324*6,576*3))
    for j,f in enumerate(fs):
        pic=Image.open(root/'第四版'/'render'/f'{f:04}.png').convert('RGB')
        dd=ImageDraw.Draw(pic)
        if f<=370:
            dd.line([xy(k,f) for k in ['triL','triT','triR','triL']],fill='cyan',width=3)
        for i,k in enumerate(anchors):
            if k.startswith('tri'):continue
            pt=xy(k,f)
            if pt is None:continue
            x,y=pt;col=['yellow','red','cyan','lime','white'][i%5]
            dd.ellipse([x-8,y-8,x+8,y+8],fill=col,outline='black')
            dd.text((x+10,y-20),k,fill=col,font_size=30,stroke_width=2,stroke_fill='black')
        dd.text((45,50),str(f),fill='white',font_size=48,stroke_width=2,stroke_fill='black')
        page.paste(pic.resize((324,576)),(324*(j%6),576*(j//6)))
    page.save(Path(__file__).parent/'anchors_valid.jpg',quality=95)
