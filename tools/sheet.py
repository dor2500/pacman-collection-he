import sys,glob,re
from PIL import Image
d=sys.argv[1]; fs=sorted(glob.glob(d+'/f*.png'),key=lambda x:int(re.findall(r'f(\d+)',x)[-1]))
ims=[Image.open(f).convert('RGB').resize((480,320),Image.NEAREST) for f in fs]
cols=3; rows=(len(ims)+cols-1)//cols
S=Image.new('RGB',(cols*480,rows*320))
for i,im in enumerate(ims): S.paste(im,((i%cols)*480,(i//cols)*320))
S.save(d+'/sheet.png'); print(len(fs))
