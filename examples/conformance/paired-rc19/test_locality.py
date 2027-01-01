from unittest.mock import patch
import unittest,os
import locality as api


class Placement(unittest.TestCase):
    def test_ignores_disallowed_missing_or_reset_counters(self):
        a={0:(0,0),1:(4,2),2:(5,5),3:(2,3),4:(50,2)}
        b={0:(0,0),1:(7,4),2:(6,7),4:(3,3)}
        self.assertEqual(api.select_cpu({1,2,3,4},a,b),2)
        self.assertIsNone(api.select_cpu({3,4},a,b))
        self.assertIsNone(api.select_cpu({1,2},a,a))

    def test_restores_on_failure(self):
        cpus={2,3}
        def change(_,mask):
            cpus.clear()
            cpus.update(mask)
        with patch.object(os,'sched_getaffinity',side_effect=lambda _:cpus.copy()), \
             patch.object(os,'sched_setaffinity',side_effect=change), \
             patch.object(api,'sample',side_effect=[{2:(20,10)},{2:(24,20)}]):
            with self.assertRaises(ValueError):
                with api.local_session() as chosen:
                    self.assertEqual(chosen,2)
                    self.assertEqual(cpus,{2})
                    raise ValueError()
            self.assertEqual(cpus,{2,3})

    def test_no_counter(self):
        with patch.object(api,'sample',side_effect=OSError()):
            with api.local_session() as chosen:
                self.assertIsNone(chosen)


if __name__=='__main__':
    unittest.main()
