from unittest.mock import Mock, patch

import requests
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient
from .models import InferenceJob
from .services import predict
from .tasks import MAX_ATTEMPTS, run_inference

class JobTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    @patch("jobs.views.run_inference.apply_async")
    def test_create_and_retrieve(self, publish):
        res = self.client.post("/api/jobs/", {"sample":"rocket"}, format="json")
        self.assertEqual(res.status_code, 202)
        job_id = res.data["id"]
        publish.assert_called_once_with(args=[job_id], task_id=job_id)
        self.assertEqual(self.client.get(f"/api/jobs/{job_id}/").data["status"], "PENDING")

    def test_invalid_input(self):
        res = self.client.post("/api/jobs/", {"sample":"../secret", "delay_ms":6000}, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertFalse(InferenceJob.objects.exists())

    @patch("jobs.views.run_inference.apply_async", side_effect=RuntimeError("broker offline"))
    def test_broker_error(self, _):
        res = self.client.post("/api/jobs/", {}, format="json")
        self.assertEqual(res.status_code, 503)
        self.assertEqual(InferenceJob.objects.get().status, "FAILURE")

    @patch("jobs.tasks.predict", return_value={"label":"rocket", "confidence":0.9, "inference_ms":5.0,"ai_total_ms":5.1})
    def test_worker_success_and_duplicate(self, predict):
        job = InferenceJob.objects.create(sample="rocket")
        run_inference.run(str(job.id))
        run_inference.run(str(job.id))
        job.refresh_from_db()
        self.assertEqual(job.status, "SUCCESS")
        self.assertEqual(job.label, "rocket")
        predict.assert_called_once()

    @patch("jobs.tasks.predict", side_effect=RuntimeError("AI offline"))
    def test_worker_error(self, _):
        job = InferenceJob.objects.create(sample="rocket")
        with self.assertRaises(RuntimeError):
            run_inference.run(str(job.id))
        job.refresh_from_db()
        self.assertEqual(job.status, "FAILURE")
        self.assertIsNone(job.confidence)

    @patch("jobs.tasks.predict", return_value={"label":"rocket", "confidence":0.9, "inference_ms":5.0,"ai_total_ms":5.1})
    def test_lost_job_is_taken_over_only_when_redelivered(self, predict):
        job = InferenceJob.objects.create(sample="rocket", status="RUNNING", attempts=1)
        run_inference.apply(args=[str(job.id)])
        predict.assert_not_called()
        self.redeliver(job)
        job.refresh_from_db()
        self.assertEqual((job.status, job.attempts), ("SUCCESS", 2))
        self.redeliver(job)
        predict.assert_called_once()

    @patch("jobs.tasks.predict")
    def test_repeatedly_lost_job_is_stopped(self, predict):
        job = InferenceJob.objects.create(sample="rocket", status="RUNNING", attempts=MAX_ATTEMPTS)
        self.redeliver(job)
        job.refresh_from_db()
        self.assertEqual(job.status, "FAILURE")
        predict.assert_not_called()

    def test_old_worker_cannot_overwrite_new_result(self):
        job = InferenceJob.objects.create(sample="rocket")

        def taken_over(_):
            InferenceJob.objects.filter(pk=job.id).update(status="SUCCESS", label="new", attempts=2)
            return {"label": "old", "confidence": 0.1, "inference_ms": 1.0, "ai_total_ms": 1.0}

        with patch("jobs.tasks.predict", side_effect=taken_over):
            run_inference.apply(args=[str(job.id)])
        job.refresh_from_db()
        self.assertEqual(job.label, "new")

    def redeliver(self, job):
        run_inference.push_request(delivery_info={"redelivered": True})
        try:
            run_inference.run(str(job.id))
        finally:
            run_inference.pop_request()


@override_settings(AI_RETRY_SECONDS=10, AI_RETRY_INTERVAL=2)
class PredictRetryTests(SimpleTestCase):
    def setUp(self):
        # 실제로 기다리지 않고 시계만 앞으로 돌린다.
        self.now = 0
        clock = patch("jobs.services.time").start()
        clock.monotonic.side_effect = lambda: self.now
        clock.sleep.side_effect = self.advance
        self.post = patch("jobs.services.requests.post").start()
        self.addCleanup(patch.stopall)
        self.job = InferenceJob(sample="rocket")

    def advance(self, seconds):
        self.now += seconds

    def test_connection_error_is_retried(self):
        ok = Mock(**{"json.return_value": {"label": "rocket"}})
        self.post.side_effect = [requests.ConnectionError(), requests.ConnectTimeout(), ok]
        self.assertEqual(predict(self.job)["label"], "rocket")
        self.assertEqual(self.post.call_count, 3)

    def test_gives_up_after_limit(self):
        self.post.side_effect = requests.ConnectionError()
        with self.assertRaises(requests.ConnectionError):
            predict(self.job)
        self.assertEqual(self.now, 10)

    def test_ai_error_and_timeout_are_not_retried(self):
        bad = Mock(**{"raise_for_status.side_effect": requests.HTTPError("503")})
        for effect, error in ((None, requests.HTTPError), (requests.ReadTimeout(), requests.ReadTimeout)):
            self.post.reset_mock()
            self.post.side_effect, self.post.return_value = effect, bad
            with self.assertRaises(error):
                predict(self.job)
            self.post.assert_called_once()
