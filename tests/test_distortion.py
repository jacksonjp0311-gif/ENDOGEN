import unittest
import torch
from endogen.diagnostics import distortion


class Distortion(unittest.TestCase):
    def test_target_loss_is_not_kl(self):
        z = torch.tensor([.3,1.,-2.,-4.],dtype=torch.float64)
        for d in (torch.zeros(4), torch.full((4,),5.), torch.tensor([-3.,-2.,1.,2.])):
            for y in range(4):
                a = distortion(z,z+d,y,64)
                self.assertLess(a["identity_error"], 1e-12)
                self.assertLess(a["integral_error"], 1e-12)
                self.assertGreaterEqual(a["kl_pq"], -1e-14)
        self.assertLess(a["excess"],0.)
        self.assertGreater(a["kl_pq"],0.)

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            distortion(torch.zeros(2),torch.tensor([0.,float("nan")]),0)
