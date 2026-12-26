import unittest
from scripts.pixel_pair import sprite, enlarge, COLORS
from PIL import ImageColor


class PixelPairTest(unittest.TestCase):
    def test_stances(self):
        ink = ImageColor.getrgb(COLORS["k"])
        for hair in (False, True):
            for reach in (False, True):
                for small in (False, True):
                    a = sprite(hair, reach, petite=small)
                    self.assertEqual(a.size, (32,48))
                    self.assertEqual(a.getbbox()[1::2], (4+2*small,44))
                    for x in (13,18):
                        y = 13+2*small
                        self.assertEqual(a.crop((x,y,x+2,y+3)).getcolors(), [(6,ink+(255,))])
                        self.assertNotEqual(a.getpixel((x,y-1))[:3], ink)
                    self.assertEqual(enlarge(a,6).size,(192,288))
                    self.assertEqual(sprite(hair,reach,left=True,petite=small).getbbox()[3],44)

    def test_blink_and_scene(self):
        from scripts.pixel_campus import campus
        closed = sprite(blink=True)
        ink = ImageColor.getrgb(COLORS["k"]) + (255,)
        for x in (13, 18):
            self.assertEqual(closed.getpixel((x, 15)), ink)
            self.assertNotEqual(closed.getpixel((x, 14)), ink)
            self.assertNotEqual(sprite().getpixel((x, 16)), ink)
        scene = campus()
        self.assertEqual(scene.size, (192, 108))
        self.assertEqual(enlarge(scene, 10).size, (1920, 1080))
        for girl, x in [(False, 67), (True, 98)]:
            a = sprite(girl, reach=True, left=girl, petite=girl)
            for i, j in [(i,j) for j in range(48) for i in range(32)]:
                pixel = a.getpixel((i,j))
                if pixel[3]:
                    self.assertEqual(scene.getpixel((x+i,44+j)),pixel[:3])

    def test_no_fractional_resize(self):
        with self.assertRaises(ValueError):
            enlarge(sprite(), 1.5)
