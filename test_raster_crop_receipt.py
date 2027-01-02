import unittest
from raster_crop_receipt import review,geometry


def image(w,h,pixels):
    return f"P3\n{w} {h}\n255\n".encode()+b" ".join(str(x).encode() for x in pixels)


class CropTests(unittest.TestCase):
    def test_pixels_and_policies(self):
        src=image(4,4,list(range(48)))
        plan={"width":"2.1","height":"2.1","x":"0.7","y":"0.7",
              "size_policy":"nearest-away","offset_policy":"nearest-away"}
        want=image(2,2,list(range(15,21))+list(range(27,33)))
        self.assertTrue(review(plan,src,want)["matched"])
        wrong=image(2,2,list(range(6))+list(range(12,18)))
        self.assertFalse(review(plan,src,wrong)["matched"])
        plan["offset_policy"]="toward-zero"
        self.assertTrue(review(plan,src,wrong)["matched"])
        with self.assertRaises(ValueError):geometry(dict(plan,x="4"),4,4)
        self.assertFalse(review(plan,src,image(1,1,[0,1,2]))["matched"])

    def test_invalid_samples(self):
        plan={"width":"1","height":"1","x":"0","y":"0","size_policy":"nearest-away","offset_policy":"nearest-away"}
        with self.assertRaises(ValueError):review(plan,image(1,1,[0,1,256]),image(1,1,[0,1,2]))


if __name__=="__main__":unittest.main()
