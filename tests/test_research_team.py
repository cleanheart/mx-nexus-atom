import unittest
from mx.research_team import TeamTask, ProviderError, call_anthropic, call_openai, run_round

GOOD_SHA="a"*40
class TestTeam(unittest.TestCase):
    def task(self):
        return TeamTask("mx-native-001","Review typed IR",GOOD_SHA)

    def test_offline_not_fake(self):
        r=run_round(self.task(),{})
        self.assertEqual(r["independent_provider_receipts"],0)
        self.assertEqual([x["status"] for x in r["records"]],["pending","pending"])
        self.assertFalse(r["auto_merge"])

    def test_both_real_callback_receipts(self):
        calls=[]
        def a(prompt):
            calls.append(("a",prompt))
            return "Proposal: type check"
        def b(prompt):
            calls.append(("b",prompt))
            return "Critique: edge case"
        r=run_round(self.task(),{"openai":a,"anthropic":b})
        self.assertEqual(r["independent_provider_receipts"],2)
        self.assertEqual(len(calls),2)
        self.assertIn("Proposal: type check",calls[1][1])
        self.assertEqual(r["verifier"]["status"],"pending_human_and_ci")

    def test_missing_critic(self):
        r=run_round(self.task(),{"openai":lambda _: "Proposal"})
        self.assertEqual(r["independent_provider_receipts"],1)

    def test_provider_error(self):
        def failing(_): raise ProviderError("Unavailable")
        r=run_round(self.task(),{"anthropic":failing})
        self.assertEqual(r["records"][1]["status"],"error")
        self.assertNotIn("response_sha256",r["records"][1])

    def test_blank_response_rejected(self):
        r=run_round(self.task(),{"openai":lambda _: " "})
        self.assertEqual(r["records"][0]["status"],"error")

    def test_bad_sha_rejected(self):
        with self.assertRaises(ValueError): run_round(TeamTask("x","work","bad"),{})

    def test_bad_task_id_rejected(self):
        with self.assertRaises(ValueError): run_round(TeamTask("bad id","work",GOOD_SHA),{})

    def test_long_task_rejected(self):
        with self.assertRaises(ValueError): run_round(TeamTask("id","x"*2000,GOOD_SHA),{})

    def test_openai_adapter(self):
        def opener(req,timeout):
            self.assertEqual(req.full_url,"https://api.openai.com/v1/chat/completions")
            return b'{"choices":[{"message":{"content":"Reviewed"}}]}'
        self.assertEqual(call_openai("test","not-a-real-key","test-model",opener),"Reviewed")

    def test_anthropic_adapter(self):
        def opener(req,timeout):
            self.assertEqual(req.full_url,"https://api.anthropic.com/v1/messages")
            return b'{"content":[{"type":"text","text":"Critical review"}]}'
        self.assertEqual(call_anthropic("test","not-a-real-key","test-model",opener),"Critical review")

    def test_bad_json_response(self):
        with self.assertRaises(ProviderError):
            call_openai("x","key","model",lambda req, timeout:b'not-json')

if __name__=="__main__": unittest.main()
