"""Draw the after-rain campus and cast at one common logical resolution."""
from PIL import Image, ImageDraw
if __package__:
    from .pixel_pair import sprite, enlarge
else:
    from pixel_pair import sprite, enlarge


def campus():
    im = Image.new("RGB", (192, 108), "#9693b2")
    d = ImageDraw.Draw(im)

    def block(x, y, w, h, color):
        d.rectangle((x, y, x+w-1, y+h-1), "#"+color)

    def steps(x, y, rows, color):
        for j, (l, r) in enumerate(rows):
            block(x+l, y+j, r-l+1, 1, color)

    # Dusk after a shower. Keep the warmest area behind the hands.
    for y, color in [(10,"bca6b6"),(18,"e4b4b2"),(27,"fac6a8"),(35,"ffdfae")]:
        block(0,y,192,50,color)
    for x,y in [(38,11),(56,16),(129,9),(162,21),(6,23)]:
        block(x,y,25,2,"ffe1be")
        block(x+7,y-2,13,2,"ffd5bb")
        block(x+12,y-3,5,1,"ffd5bb")
        block(x+27,y+1,4,1,"ffe1be")
    steps(96,21,[(0,3),(-2,5),(-3,6)]+[(-4,7)]*6+[(-3,6),(-2,5),(0,3)],"fff4c6")
    block(87,29,19,1,"ffdfae")
    for x,y in [(111,17),(117,15),(107,13)]:
        block(x,y,1,1,"625575")
        block(x+1,y+1,2,1,"625575")
        block(x+3,y,1,1,"625575")
    for _, color, peaks in [(0,"af8da1",[(0,31),(29,24),(55,36),(76,29),(95,38),(132,21),(161,34),(191,25)]),
                                (1,"827b99",[(0,42),(40,31),(87,48),(121,36),(144,40),(171,28),(191,38)]),
                                (2,"626785",[(0,48),(61,41),(98,54),(135,44),(157,49),(191,35)])]:
        for (x,y),(u,v) in zip(peaks,peaks[1:]):
            for i in range(x,u+1):
                top = y+(v-y)*(i-x)//(u-x)
                block(i,top,1,68-top,color)
    # School and clock tower
    block(4,36,61,33,"8b606c")
    block(6,37,58,31,"f0bd98")
    block(3,33,63,4,"6a5367")
    block(4,33,61,1,"f38f77")
    for y in (40,49,58):
        block(5,y+5,59,2,"b47777")
        for x in range(8,61,7):
            block(x,y,5,5,"644e65")
            block(x+1,y+1,3,3,"ffdb92" if (x+y)%3 else "a89bb0")
            block(x+2,y+1,1,3,"ae7778")
    block(28,31,15,33,"c08779")
    block(30,30,11,34,"ffd29f")
    for i in range(8):
        block(35-i,24+i,1+i*2,2,"724f63")
        block(35-i,24+i,1,1,"ffab7a")
    block(30,33,11,2,"dd8970")
    block(32,36,7,7,"8b606c")
    block(33,37,5,5,"fff1be")
    block(35,37,1,3,"72566a")
    block(36,40,1,1,"72566a")
    for y in (46,55):
        block(32,y,7,6,"ae7778")
        block(33,y+1,5,4,"715a71")
    # Court, hoop and wet highlights
    block(0,63,192,20,"85849a")
    block(8,65,154,1,"efc6ac")
    block(8,75,154,1,"efc6ac")
    block(133,68,20,7,"b9787b")
    block(132,68,1,7,"efc6ac")
    block(148,54,2,17,"44455e")
    block(139,52,11,7,"534962")
    block(140,53,9,5,"ffe1b8")
    block(143,55,3,3,"cc756c")
    block(141,58,6,1,"863f56")
    block(142,59,4,2,"f3cdb2")
    for x,y,w in [(69,69,7),(117,72,8),(46,71,10),(135,73,6),(149,69,5)]:
        block(x,y,w,1,"ffd798")
    def tree(x,y,pink):
        dark,mid,light = ("925572","cf7189","ffac9f") if pink else ("414660","52637a","788683")
        block(x-1,y-13,3,14,"4a394e")
        for a,b,r in [(-7,-9,6),(5,-10,8),(0,-15,7)]:
            for i in range(-r,r+1):
                w = r-max(0,abs(i)-r//2)
                block(x+a-w,y+b+i,2*w+1,1,dark if i>2 else mid)
            block(x+a-4,y+b-r,7,2,light)
            block(x+a-6,y+b-r+2,4,2,light)
            block(x+a+2,y+b-r+3,2,1,light)
    for x,y,p in [(9,72,False),(21,74,True),(55,67,False),(185,71,False),(168,71,True)]:
        tree(x,y,p)
    # Rails, polished stone and a few shallow puddles
    block(0,81,192,27,"736376")
    block(0,85,192,23,"99808a")
    for y in (88,96,107):
        block(0,y,192,1,"755f76")
        block(0,y+1,192,1,"b28c90")
    for x in range(-3,211,28):
        for y in range(84,108):
            block(x+(x-96)*(y-84)//180,y,1,1,"80687b")
    for x,y,w in [(23,93,25),(98,91,19),(120,102,27),(52,104,33),(167,97,20)]:
        block(x-w//2,y,w,2,"c39492")
        block(x-w//3,y-1,w*2//3,4,"c39492")
        block(x-w//4,y,w//2,1,"ffd59d")
        block(x+2,y+2,4,1,"ffe6b0")
    for x in range(4,192,13):
        block(x,74,2,8,"383349")
        block(x,74,1,7,"64526a")
    for y in (73,80):
        block(0,y,192,3,"39354d")
        block(0,y,192,1,"e59c80")
    for x in (0,184):
        block(x,0,8,86,"52435b")
        block(x+2,0,4,83,"80596c")
    for x in (4,166):
        block(x,84,22,8,"533e55")
        block(x+1,85,20,5,"a45862")
        block(x-1,83,24,2,"df806a")
        for j in range(7):
            u=x+3*j
            v=77+j*7%4
            block(u,v,4,83-v,"44536a")
            block(u,v,3,2,"829273")
            block(u+1,v-2,2,3,"ffe397" if j%2 else "ff9f91")
            block(u,v-1,4,1,"ffe397" if j%2 else "ff9f91")
    for i in range(2):
        for j,h in enumerate([23,19,20,13,15,10,8,9,5,3,4]):
            x=(187-5*j if i else 5*j)
            block(x,0,5,h,"403952")
            block(x,0,5,max(1,h-3),"5f5970")
            block(x,h-3,2,1,"917183")
            if j in (1,4,6):
                block(x,h,2,6,"a96988")
                block(x,h+2,1,5,"eda2a0")
    for girl,x in [(False,67),(True,98)]:
        block(x+5,88,22,2,"705465")
        block(x+8,88,16,1,"44394f")
        actor = sprite(girl,reach=True,left=girl,petite=girl)
        im.paste(actor,(x,44),actor)
    return im


if __name__ == "__main__":
    scene = campus()
    enlarge(scene,5).save("CampusPreview.png")
    enlarge(scene,10).save("CampusPair.png")
