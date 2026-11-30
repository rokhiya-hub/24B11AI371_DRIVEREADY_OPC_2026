import unittest
from task import lookup
class InventoryTests(unittest.TestCase):
    def test_budget(self): self.assertEqual([r['price_inr'] for r in lookup('frames below 400')], ['349'])
    def test_quantity(self): self.assertEqual(lookup('99 keychains'), [])
    def test_bookmark(self): self.assertEqual(lookup('bookmarks under 150')[0]['price_inr'],'99')
if __name__=='__main__': unittest.main()
