import os
import subprocess
import unittest

import test_project
import cms
import viewer


class Viewer(unittest.TestCase):
    setUp = test_project.Project.setUp
    cli = test_project.Project.cli

    def sample(self):
        d = cms.read(self.root/"90_Data/project.json")
        a = d["assets"][0]
        d["assets"] = [dict(a, id="view"+str(i), angle=i) for i in range(0,360,45)]
        d["assets"].append(dict(a, id="top", angle=None, detail=1))
        cms.save(self.root, d)
        self.cli("build")
        return (self.root/"index.html").read_text(encoding="utf8")

    def test_portable(self):
        page = self.sample()
        self.assertEqual(page.count("</script>"),1)
        self.assertNotIn(str(self.tmp),page)
        self.assertNotIn("/*DATA*/",page)
        self.assertIn("%E9%A0%AD",page)
        self.assertEqual(page.count('"origin": "source"'),9)
        self.assertNotIn("https://",page)

    @unittest.skipUnless(os.environ.get("CMS_BROWSER"), "Set CMS_BROWSER to a Chromium executable")
    def test_browser(self):
        page = self.sample()
        checks = """
        let seen=[];
        for(let i=0;i<8;i++){seen.push(current.angle);$('next').click();}
        if(seen.join()!= '0,45,90,135,180,225,270,315'||current.angle!==0)throw Error('turn');
        $('prev').click();
        if(current.angle!==315)throw Error('wrap');
        $('compare').selectedIndex=2;fit();
        if($('cut').hidden)throw Error('slider');
        $('compare').selectedIndex=1;fit();
        if(!screenBox.classList.contains('pair'))throw Error('pair');
        document.body.dataset.passed='yes';
        """
        self.browser(page,checks)

    def browser(self,page,checks):
        file = self.root/"smoke.html"
        file.write_text(page.replace("</script>",checks+"</script>"),encoding="utf8")
        result = subprocess.run([os.environ["CMS_BROWSER"],"--headless","--disable-gpu",
            "--no-first-run","--disable-background-networking","--user-data-dir="+str(self.tmp/"profile"),
            "--dump-dom",file.as_uri()],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=30)
        self.assertIn(b'data-passed="yes"',result.stdout[:5000])
