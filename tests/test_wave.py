import subprocess
import unittest

from e07.wave import BIN, forecast, read


class SyntheticWave(unittest.TestCase):
    def test_limits(self):
        for seconds,cap,status in ((170,6,"WITHIN_ESTIMATE"),(175,6,"RESOURCE_LIMIT"),
                                   (170,5,"RESOURCE_LIMIT")):
            self.assertEqual(forecast(seconds,[1]*6,cap)["status"],status)
        with self.assertRaises(ValueError):
            forecast(1,[1]*5,10)

    def test_native(self):
        for request in (b"7 0 1",b"116280 2 1",b"5005 1 2"):
            self.assertNotEqual(subprocess.run([BIN],input=request).returncode,0)
        data = subprocess.check_output([BIN],input=b"5005 1 1",timeout=60)
        result = read(data,5005,1,1)
        self.assertGreaterEqual(result["steps"],40)
        for args in ((data,5005,0,1),(data,5005,1,0),(data[:-100],5005,1,1)):
            with self.assertRaises(ValueError):
                read(*args)
