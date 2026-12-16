import os,re,unittest
from unittest.mock import patch
import pro,studio

class StudioTests(unittest.TestCase):
    def test_opacity(self):
        for value in (None,"invalid","0","101"):
            self.assertEqual(studio.opacity(value,True),0.92)
        self.assertEqual(studio.opacity("85",True),0.85)
        self.assertEqual(studio.opacity("85",False),1.0)
        self.assertEqual(studio.opacity("100",True),1.0)

    def test_width(self):
        for groups in ("","icons","powericons"):
            with patch.dict(os.environ,BT_GLYPHS=groups):
                for w in range(20,220):
                    line=pro.bar(w,"~/Projects/"+"a"*64,"feature/test-branch",127,10.2,"12:00","dev")
                    plain=re.sub(r"\x1b\[[\d;]*m","",line)
                    self.assertEqual(pro.cells(plain),w-1)
    def test_header(self):
        info=[("OS","Kali GNU/Linux Rolling"),("Kernel","6.19"),("Desktop","Xfce"),("Memory","1 / 6 GiB")]
        for width in range(10,180):
            rows=pro.header(width,"SAMPLE","me@pc",info)
            self.assertEqual(len(rows),5 if width>=62 else 2)
            for row in rows:
                plain=re.sub(r"\x1b\[[\d;]*m","",row)
                self.assertLess(pro.cells(plain),width)
                if width>=62:
                    self.assertIn("#",plain)
                    self.assertTrue(plain.split("│")[0].isascii())
        self.assertIn("1 / 6 GiB",rows[-1])

    def test_prompt(self):
        line=pro.bar(110,"~/P\n","\x1bmain",0,0,"12:30","")
        self.assertIn("main",line)
        self.assertNotIn("\x1bmain",line)
        self.assertNotIn("\n",line)
        self.assertIn("12:30",line)

if __name__=="__main__":
    unittest.main()
