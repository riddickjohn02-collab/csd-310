import unittest
from unittest.mock import Mock
import bacchus_setup as s

class SetupTests(unittest.TestCase):
    def test_existing_database_is_not_modified(self):
        c = Mock()
        c.fetchall.return_value = [('employee',)]
        with self.assertRaises(RuntimeError):
            s.initialize(c)
        commands = [x.args[0] for x in c.execute.call_args_list]
        self.assertFalse(any(q.startswith(('CREATE TABLE','INSERT','DROP','UPDATE','DELETE')) for q in commands))
    def test_fresh_database_creates_and_seeds_every_table(self):
        c = Mock()
        c.fetchall.return_value = []
        c.fetchone.side_effect = [(n,) for n in s.EXPECTED_COUNTS.values()]
        self.assertTrue(s.initialize(c))
        commands = [x.args[0] for x in c.execute.call_args_list]
        self.assertEqual(sum(q.startswith('CREATE TABLE') for q in commands),12)
        self.assertEqual(sum(q.startswith('INSERT INTO') for q in commands),12)
    def test_complete_existing_database_is_left_untouched(self):
        c=Mock()
        c.fetchall.return_value=[(t,) for t in s.EXPECTED_COUNTS]
        c.fetchone.side_effect=[(n,) for n in s.EXPECTED_COUNTS.values()]
        self.assertFalse(s.initialize(c))
        commands=[x.args[0] for x in c.execute.call_args_list]
        self.assertFalse(any(q.startswith(('CREATE TABLE','INSERT','DROP','UPDATE','DELETE')) for q in commands))
    def test_bad_count_raises(self):
        c=Mock(); c.fetchall.return_value=[]; c.fetchone.return_value=(0,)
        with self.assertRaises(RuntimeError): s.initialize(c)

if __name__=='__main__': unittest.main()
