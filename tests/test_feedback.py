import json
from pathlib import Path
import shutil
import subprocess
import unittest

import test_project
import cms


class Feedback(unittest.TestCase):
    cli = test_project.Project.cli
    generate = test_project.Project.generate

    def setUp(self):
        test_project.Project.setUp(self)
        self.generate()
        self.cli("finish-round")
        self.file = self.tmp/"review.json"
        self.state = self.root/"90_Data/project.json"
        self.entry = dict(id="H", version=1, action="baseline", review_id="r01",
                          note="肩", marks=[dict(type="rect",x=.1,y=.2,w=.5,h=.4)])
        self.payload = dict(character_id="K", schema_version=1, entries=[self.entry])

    def apply(self):
        self.file.write_text(json.dumps(self.payload))
        return self.cli("import-review",self.file)

    def test_protection(self):
        self.apply()
        self.assertEqual(self.apply()["grades"]["S"],1)
        self.assertEqual(len(cms.read(self.state)["reviews"]),1)
        self.cli("resume","--confirmed","--mode","revise","--items","H")
        with self.assertRaises(ValueError):
            self.cli("reserve","H")

    def test_validation(self):
        before = self.state.read_bytes()
        for bad in [dict(version=2),dict(marks=[dict(type="point",x=2,y=0)]),
                    dict(action="bad"),dict(marks=[dict(type="rect",x=.8,y=0,w=.3,h=.3)])]:
            self.payload["entries"] = [self.entry,dict(self.entry,id="REF",review_id="r02",**bad)]
            with self.assertRaises(ValueError):
                self.apply()
        self.payload["character_id"]="Z"
        with self.assertRaises(ValueError):
            self.apply()
        self.assertEqual(before,self.state.read_bytes())

    @unittest.skipUnless(shutil.which("node"),"Node required for viewer logic test")
    def test_ui_round_trip(self):
        import test_viewer
        page = test_viewer.Viewer.sample(self)
        self.file = self.tmp/"from-browser.json"
        subprocess.run(["node",str(Path(__file__).with_name("viewer.cjs")),
                        str(self.root/"index.html"),str(self.file)],check=True)
        self.cli("import-review", self.file)
        self.cli("import-review", self.file)
        record, = cms.read(self.state)["reviews"]
        self.assertEqual(record["marks"][0]["type"],"point")
        self.assertEqual(record["marks"][1]["w"],.5)
        self.assertEqual(record["action"],"revise")
        self.cli("build")
        self.assertIn(record["review_id"],(self.root/"index.html").read_text(encoding="utf8"))
