import tempfile
import unittest
from pathlib import Path
from compare import compare

class Pairs(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.x, self.y = [Path(td.name)/s for s in ("model","trace")]
        self.header = Path("template.csv").read_text()
        self.x.write_text(self.header+"s11_abs,connector,100000000,0,0.3,0.03,m,\npower_dbm,port,100000000,100,-20,0.6,m,\n")
        self.raw = "power_dbm,port,100000000,100,-21,0.8,t,cal\ns11_abs,connector,100000000,0,0.4,0.04,t,cal\n"
        self.y.write_text(self.header+self.raw)

    def test_units_order_and_residual(self):
        p,s = compare(self.x,self.y)
        self.assertEqual((p["residual"],p["combined_standard_uncertainty"]),(-1,1))
        self.assertAlmostEqual(s["residual"],0.1)
        self.assertAlmostEqual(s["combined_standard_uncertainty"],0.05)

    def test_reject_invalid(self):
        for old,new in (("port","wrong"),("100000000","100000001"),("100,-21","10,-21"),
                        (",cal",","),("0.8","nan"),("0.8","-0.2"),("0.4","inf"),(",t,",",m,"),("s11_abs","unknown")):
            with self.subTest(change=old,new=new):
                self.y.write_text(self.header+self.raw.replace(old,new))
                with self.assertRaises(ValueError):
                    compare(self.x,self.y)
        self.y.write_text(self.header+self.raw*2)
        with self.assertRaises(ValueError):
            compare(self.x,self.y)

    def test_mixed_sources_and_duplicate_columns(self):
        self.y.write_text(self.header+self.raw.replace(",t,cal",", m ,cal",1))
        with self.assertRaises(ValueError):
            compare(self.x,self.y)
        self.y.write_text(self.header.replace("value","value,value")+self.raw)
        with self.assertRaises(ValueError):
            compare(self.x,self.y)

    def test_standardized_residuals(self):
        p,s = compare(self.x,self.y)
        self.assertEqual(p["standardized_residual"],-1)
        self.assertAlmostEqual(s["standardized_residual"],2)
