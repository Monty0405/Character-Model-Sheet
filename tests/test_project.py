import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]/"skills/character-model-sheet/scripts"
sys.path.insert(0, str(SCRIPTS))
import cms


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.root = self.tmp/"角色"
        self.pic = self.tmp/"test.png"
        self.pic.write_bytes(base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="))
        self.meta = self.tmp/"meta.json"
        self.meta.write_text(json.dumps(dict(title="頭", category="head", group="face",
                                             description="</script>", angle=0)))
        plan = self.tmp/"plan.json"
        plan.write_text(json.dumps(dict(requirements=["H","B"], decisions=[])))
        self.cli("init","K","--preset","Detailed")
        self.cli("register","REF",self.pic,self.meta,"--source")
        self.cli("plan",plan)
        self.cli("begin","--confirmed")

    def cli(self,*args):
        return cms.main([str(self.root),*map(str,args)])

    def generate(self, grade="A"):
        token = self.cli("reserve","H")["token"]
        return self.cli("record",token,self.pic,self.meta,"--grade",grade)

    def test_gate(self):
        self.generate()
        self.cli("finish-round")
        with self.assertRaises(ValueError):
            self.cli("reserve","B")
        self.cli("resume","--confirmed","--mode","revise","--items","H")
        with self.assertRaises(ValueError):
            self.cli("reserve","B")
        self.generate()
        self.assertEqual(self.cli("validate")["accepted"],1)
        self.assertEqual(len(list((self.root/"98_Superseded").glob("*.png"))),1)
        self.assertEqual(self.cli("status")["remaining"],108)

    def test_attempts(self):
        for i in range(5):
            self.generate("D")
        with self.assertRaises(ValueError):
            self.generate()
        self.assertEqual(self.cli("status")["remaining"],105)

    def test_last_slot(self):
        self.cli("finish-round")
        self.cli("resume","--confirmed","--mode","expand","--items","H","B")
        path = self.root/"90_Data/project.json"
        d = cms.read(path)
        d["events"] = [dict(type="output", id=str(i)) for i in range(109)]
        cms.save(self.root,d)
        workers = [subprocess.Popen([sys.executable,str(SCRIPTS/"cms.py"),str(self.root),"reserve",key],
                   stdout=subprocess.PIPE,stderr=subprocess.PIPE) for key in ["H","B"]]
        for w in workers:
            w.communicate(timeout=20)
        self.assertEqual(sorted(w.returncode for w in workers),[0,1])
        token = next(iter(self.cli("status")["pending"]))
        self.cli("record",token,self.pic,self.meta,"--grade","D")
        self.assertEqual(self.cli("status")["remaining"],0)
        self.assertEqual(self.cli("extend","2","approved","--confirmed")["remaining"],2)

    def test_paths(self):
        with self.assertRaises(ValueError):
            cms.inside(self.tmp,"../escape")
        with self.assertRaises(ValueError):
            self.cli("init","K")
