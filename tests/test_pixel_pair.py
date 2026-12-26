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
                        self.assertEqual(a.crop((x,y,x+2,y+4)).getcolors(), [(8,ink+(255,))])
                        self.assertNotEqual(a.getpixel((x,y-1))[:3], ink)
                    self.assertEqual(enlarge(a,6).size,(192,288))
                    self.assertEqual(sprite(hair,reach,left=True,petite=small).getbbox()[3],44)

    def test_no_fractional_resize(self):
        with self.assertRaises(ValueError):
            enlarge(sprite(), 1.5)
