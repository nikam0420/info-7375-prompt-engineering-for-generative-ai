import unittest, hashlib
from datetime import datetime, timezone
from gate import create_proposal, validate_proposal, record_decision

class ScopeAudit(unittest.TestCase):
    def setUp(self):
        self.t = datetime.now(timezone.utc)
        text = "Data Engineer requiring 2 years of experience with SQL and ETL."
        self.job = dict(id="TEST-101", company="stripe", title="Data Engineer",
            location="Boston, United States", experience="2 years", evidence=text,
            url="https://example.org/jobs/101", collected_at=self.t.isoformat(),
            description_sha256=hashlib.sha256(text.encode()).hexdigest(),
            eligibility="compatible", status="open", simulation=True)

    def check(self,*jobs):
        return validate_proposal(create_proposal(list(jobs), self.t), self.t)

    def test_new_approval_of_seven_years(self):
        text = self.job["evidence"].replace("2 years","7 years")
        job = dict(self.job, experience="7 years", evidence=text,
                   description_sha256=hashlib.sha256(text.encode()).hexdigest())
        p = create_proposal([job],self.t)
        self.assertEqual(record_decision(p,"owner","APPROVE",self.t)["decision"],"REFUSE")

    def test_batch_precedence(self):
        a = dict(self.job,status="closed")
        b = dict(self.job,id="B",evidence="")
        c = dict(self.job,id="C",eligibility="conflict")
        for items in [(a,b,c),(b,c,a),(c,a,b)]:
            result = self.check(*items)
            self.assertEqual(result["decision"],"REFUSE")
            self.assertCountEqual([r["decision"] for r in result["items"]],
                                  ["DEFER","ESCALATE","REFUSE"])
        self.assertEqual(self.check(b,c)["decision"],"ESCALATE")

    def test_scope(self):
        for field,value in [("title","Sales Manager"),("location","London, UK"),
                            ("url","https://stripe.com.evil.example/jobs/101"),
                            ("description_sha256","invalid"),("evidence","edited")]:
            with self.subTest(field=field):
                self.assertEqual(self.check(dict(self.job,**{field:value}))["decision"],"REFUSE")

    def test_real_claim_requires_review(self):
        job = dict(self.job,simulation=False,url="https://stripe.com/jobs/search?gh_jid=101")
        self.assertEqual(self.check(job)["decision"],"DEFER")
        self.assertTrue(self.check(self.job)["simulation"])
        self.assertEqual(self.check(self.job)["decision"],"READY")

    def test_ambiguous_experience(self):
        self.assertEqual(self.check(dict(self.job,experience="Unknown"))["decision"],"DEFER")
