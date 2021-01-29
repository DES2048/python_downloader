import unittest
from unittest.mock import (
    mock_open, patch, MagicMock
)
from pathlib import Path
from utils import (
    read_json,
    read_done_links,
    filter_links_by_cmp_file
)

class TestUtilsFuncs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open('./fixtures/done_links.txt') as f:
            cls._links_str = f.read()  
        
        cls._links_set = set(
            ['link1', 'link2', 'link3']
        )
        
        with open('./fixtures/links_test.json') as f:
            cls._links_all= read_json(f)
        
        with open('./fixtures/links_filtered.json') as f:
            cls._links_filtered = read_json(f)
             
    def test_read_done_links_empty(self):
        
        with patch.object(Path, 'exists', return_value=False):
            link_set = read_done_links('existed')
            
            self.assertEqual(link_set, set())
     
    def test_read_done_links_exists(self):
        open_mock = mock_open(
            read_data=self._links_str
        )
       
        with patch.object(Path, 'exists', return_value=True):
            with patch('builtins.open', open_mock):
                link_set = read_done_links('existed')
            
            self.assertEqual(
                link_set, 
                self._links_set)
    
    def test_filter_links_from_file(self):
        
        sub_tests= {
            "empty": {
                "cmp_set": set(),
                "expected": self._links_all
            },
            "filter": {
                "cmp_set": self._links_set,
                "expected": self._links_filtered
            },
            
        }
        for name, pars in sub_tests.items():
            with self.subTest(name=name):
                with patch('utils.read_done_links', MagicMock(return_value=pars['cmp_set'])):
                    given = filter_links_by_cmp_file(self._links_all,"")
        
                self.assertListEqual(
                    given,
                    pars['expected']
                )
            
    def test_write_result(self):
        pass
                        
if __name__ == '__main__':
    #print(dir(__builtins__))
    unittest.main()     