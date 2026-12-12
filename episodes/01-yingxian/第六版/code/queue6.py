import json,sys
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'work'
folder,width,samples,*names=sys.argv[1:]
if not names:names=[f'in{i:03}' for i in range(1,73)]+[f'out{i:03}' for i in range(0,48)]
cfg={'folder':folder,'w':int(width),'samples':int(samples),'names':names}
(w/folder).mkdir(exist_ok=True)
assert not (w/'camera.queue').exists()
(w/'temp.json').write_text(json.dumps(cfg));(w/'temp.json').rename(w/'camera.queue')
