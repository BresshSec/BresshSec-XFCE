import os,re,unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET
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
    def test_svg(self):
        xml=studio.svg("TEST","me@pc",[("OS","X & Y <Z>")]*6)
        root=ET.fromstring(xml)
        self.assertIn("X & Y <Z>","".join(root.itertext()))
        self.assertEqual(len(root.findall("{*}rect")),9)
        self.assertIn("TEST","".join(root.itertext()))
    def test_prompt(self):
        line=pro.bar(110,"~/P\n","\x1bmain",0,0,"12:30","")
        self.assertIn("main",line)
        self.assertNotIn("\x1bmain",line)
        self.assertNotIn("\n",line)
        self.assertIn("12:30",line)

if __name__=="__main__":
    unittest.main()
