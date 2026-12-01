from pathlib import Path
import unittest

from analysis import analyze_all_vms, summary_stats
from cluster_design import compute_cluster_design, compute_odf_design
from i18n import get_translations
from migration_plan import build_migration_phases, generate_plan_markdown
from rvtools_parser import filter_vms_for_migration, get_vm_data, load_rvtools


ROOT = Path(__file__).resolve().parents[1]


class SampleWorkflowTests(unittest.TestCase):
    def test_sample_file_runs_through_the_core_workflow(self):
        sheets = load_rvtools(ROOT / "sample_rvtools.csv")
        vm_data = filter_vms_for_migration(get_vm_data(sheets))
        recommendations = analyze_all_vms(vm_data)
        stats = summary_stats(vm_data, recommendations)
        translations = get_translations("en")
        phases = build_migration_phases(recommendations, translations)
        report = generate_plan_markdown(
            sheets, recommendations, stats, translations
        )

        self.assertEqual(len(vm_data), 3)
        self.assertEqual(stats["ready"], 3)
        self.assertEqual(len(phases), 4)
        self.assertIn("Migration", report)

    def test_cluster_and_odf_sizing_provide_minimum_ha_capacity(self):
        design = compute_cluster_design(
            total_vcpus=12,
            total_memory_gib=48,
            worker_cores=32,
            worker_memory_gib=128,
        )
        storage = compute_odf_design(
            workload_storage_gb=500,
            num_worker_nodes=design.workers_needed,
            disks_per_node=2,
            disk_size_gb=1000,
        )

        self.assertEqual(design.workers_needed, 3)
        self.assertTrue(storage.sufficient)


if __name__ == "__main__":
    unittest.main()

