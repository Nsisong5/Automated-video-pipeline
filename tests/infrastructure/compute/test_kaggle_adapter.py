import unittest
from unittest.mock import patch, MagicMock
from uuid import uuid4
import json
import os
from infrastructure.compute.kaggle.adapter import KaggleComputeAdapter
from application.ports import ComputeJobStatus, ComputeWorkload

class TestKaggleComputeAdapter(unittest.TestCase):
    def setUp(self):
        self.adapter = KaggleComputeAdapter()

    @patch("infrastructure.compute.kaggle.adapter.KaggleComputeAdapter._run_cli")
    def test_get_status_classification(self, mock_run):
        job_id = uuid4()
        self.adapter.in_flight_jobs[job_id] = "user1"
        
        # Test SUCCESS
        mock_run.return_value = MagicMock(stdout="complete", returncode=0)
        self.assertEqual(self.adapter.get_status(job_id), ComputeJobStatus.SUCCEEDED)
        
        # Test NETWORK FAILURE
        mock_run.return_value = MagicMock(stdout="temporary failure in name resolution", returncode=0)
        self.assertEqual(self.adapter.get_status(job_id), ComputeJobStatus.UNKNOWN_NETWORK_ERROR)
        
        # Test KERNEL ERROR
        mock_run.return_value = MagicMock(stdout="KernelWorkerStatus.ERROR", returncode=0)
        self.assertEqual(self.adapter.get_status(job_id), ComputeJobStatus.FAILED)


    @patch("infrastructure.compute.kaggle.adapter.notebook_control")
    @patch("infrastructure.compute.kaggle.adapter.logger")
    @patch("shutil.rmtree")
    @patch("infrastructure.compute.kaggle.adapter.os.path.exists")
    @patch("infrastructure.compute.kaggle.adapter.os.walk")
    def test_get_result_logs_error_when_no_artifact_found(self, mock_walk, mock_exists, mock_rmtree, mock_logger, mock_notebook):

        job_id = uuid4()
        self.adapter.in_flight_jobs[job_id] = "user1"
        
        mock_exists.return_value = True
        mock_walk.return_value = [("dir", [], ["file.txt"])] # No mp4/mov
        
        with self.assertRaises(RuntimeError):
            self.adapter.get_result(job_id)
        
        # Verify error was logged
        self.assertTrue(any(f"[job_id={job_id}] KaggleComputeAdapter: No valid artifacts found" in call.args[0] for call in mock_logger.error.call_args_list))

    @patch("infrastructure.compute.kaggle.adapter.notebook_control")
    @patch("infrastructure.compute.kaggle.adapter.get_next_account")
    def test_submit_passes_full_workload_with_reference_assets(self, mock_get_account, mock_notebook):
        mock_get_account.return_value = {"username": "testuser"}
        workload = ComputeWorkload(
            jobs=[{"prompt": "test prompt", "duration_seconds": 5}],
            reference_assets=[{"asset_id": "ref_1", "creation": {"method": "generate", "prompt": "ref prompt"}}]
        )
        self.adapter.submit(workload)
        mock_notebook.push_job_request.assert_called_once_with("testuser", workload)


if __name__ == '__main__':
    unittest.main()

