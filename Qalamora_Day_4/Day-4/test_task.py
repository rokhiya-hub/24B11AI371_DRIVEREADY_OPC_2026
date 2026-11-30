import unittest
from task import Order, OrderSession, HEADERS, get_price, check_availability
class FakeSheet:
    def __init__(self): self.rows=[]
    def row_values(self,n): return HEADERS
    def append_row(self,row,**kwargs): self.rows.append(row)
class Tests(unittest.TestCase):
    def test_price(self): self.assertEqual(get_price('bookmarks',3),297)
    def test_unknown(self): self.assertFalse(check_availability('mug'))
    def test_invalid_qty(self):
        with self.assertRaises(ValueError): get_price('bookmark',0)
    def test_confirm(self):
        sheet=FakeSheet(); s=OrderSession(sheet); self.assertEqual(s.confirm(),'No pending order.')
        s.stage(Order(name='Amina',item='bookmark',qty=2,date='Friday',language='Urdu',inscription='Noor'))
        self.assertEqual(len(sheet.rows),0); self.assertEqual(s.confirm(),'Test order saved.'); self.assertEqual(sheet.rows[0][-1],198); s.confirm(); self.assertEqual(len(sheet.rows),1)
    def test_cancel(self):
        s=OrderSession(); s.stage(Order(name='Amina',item='bookmark',qty=2,date='Friday',language='Urdu',inscription='Noor')); s.cancel(); self.assertIsNone(s.pending)
if __name__=='__main__': unittest.main()
