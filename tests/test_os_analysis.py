import unittest
from unittest.mock import patch

import pandas as pd

from os_analysis import (
    _match_rh_support,
    _parse_rh_lifecycle,
    compute_os_analysis,
)


API_PAYLOAD = {
    "data": [
        {
            "name": "Red Hat Enterprise Linux",
            "versions": [
                {
                    "name": "9",
                    "type": "Full Support",
                    "phases": [
                        {
                            "name": "Full support",
                            "end_date": "2027-05-31T00:00:00.000Z",
                        }
                    ],
                },
                {
                    "name": "8",
                    "type": "Maintenance Support",
                    "phases": [
                        {
                            "name": "Maintenance support",
                            "end_date": "2029-05-31T00:00:00.000Z",
                        }
                    ],
                },
            ],
        }
    ]
}


class RedHatSupportAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.lifecycle = _parse_rh_lifecycle(API_PAYLOAD)

    def test_full_rhel_names_and_vmware_ids_match_lifecycle_data(self):
        cases = {
            "Red Hat Enterprise Linux 9 (64-bit)": "9",
            "Red Hat Enterprise Linux Server release 8.10 (Ootpa)": "8",
            "rhel9_64Guest": "9",
        }

        with patch("os_analysis._get_rh_lifecycle", return_value=self.lifecycle):
            for guest_os, major in cases.items():
                with self.subTest(guest_os=guest_os):
                    result = _match_rh_support(guest_os)
                    self.assertEqual(result, self.lifecycle[major])
                    self.assertNotIn("Version not in database", result[2])

    def test_rhel_compatible_distributions_are_not_reported_as_red_hat_support(self):
        for guest_os in ("Rocky Linux 9", "AlmaLinux 9", "CentOS Stream 9"):
            with self.subTest(guest_os=guest_os):
                status, _, note = _match_rh_support(guest_os)
                self.assertEqual(status, "other")
                self.assertIn("Not covered", note)

    def test_os_analysis_uses_api_phase_and_end_date(self):
        vm_df = pd.DataFrame(
            [
                {
                    "vm": "rhel-vm",
                    "guest_os": "Red Hat Enterprise Linux 8 64-bit",
                    "cpus": 4,
                }
            ]
        )

        with patch("os_analysis._get_rh_lifecycle", return_value=self.lifecycle):
            result = compute_os_analysis(vm_df).iloc[0]

        self.assertEqual(result["rh_status"], "maintenance")
        self.assertEqual(result["rh_date"], "2029-05-31")
        self.assertIn("Product Life Cycle API", result["rh_note"])


if __name__ == "__main__":
    unittest.main()
