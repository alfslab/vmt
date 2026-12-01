import json
import unittest

from deploy_prototype import (
    build_destroy_script,
    build_install_config,
    build_run_script,
    validate_base_domain,
    validate_cluster_name,
    validate_pull_secret,
)


class DeploymentPrototypeTests(unittest.TestCase):
    def test_valid_inputs(self):
        self.assertTrue(validate_cluster_name("migration-01")[0])
        self.assertTrue(validate_base_domain("example.com")[0])
        self.assertTrue(
            validate_pull_secret(json.dumps({"auths": {"registry.example": {}}}))[0]
        )

    def test_invalid_cluster_names(self):
        for value in ("", ".", "-", "Uppercase", "ends-"):
            with self.subTest(value=value):
                self.assertFalse(validate_cluster_name(value)[0])

    def test_invalid_pull_secrets(self):
        for value in ("auths but not JSON", "{}", '{"auths": []}', '{"auths": {}}'):
            with self.subTest(value=value):
                self.assertFalse(validate_pull_secret(value)[0])

    def test_generated_shell_scripts_quote_user_paths(self):
        hostile_path = "./cluster; $(touch /tmp/amt-injected)"
        run_script = build_run_script("aws", "demo", install_dir=hostile_path)
        destroy_script = build_destroy_script(install_dir=hostile_path)

        expected = "INSTALL_DIR='./cluster; $(touch /tmp/amt-injected)'"
        self.assertIn(expected, run_script)
        self.assertIn(expected, destroy_script)

    def test_install_config_contains_validated_values(self):
        config = build_install_config(
            platform="aws",
            cluster_name="demo",
            base_domain="example.com",
            pull_secret_content=json.dumps({"auths": {"registry.example": {}}}),
            aws_region="eu-central-1",
        )
        self.assertIn('name: "demo"', config)
        self.assertIn('region: "eu-central-1"', config)

    def test_install_config_rejects_unvalidated_direct_calls(self):
        with self.assertRaises(ValueError):
            build_install_config(
                platform="aws",
                cluster_name="demo\nplatform: {}",
                base_domain="example.com",
                pull_secret_content=json.dumps(
                    {"auths": {"registry.example": {}}}
                ),
            )


if __name__ == "__main__":
    unittest.main()

