import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import bot
from report import make_report

class BotTests(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(bot.normalize_url("example.com"),"https://example.com")
        for url in ("file:///etc/passwd","http://user:pass@example.com","http://example.com:8080"):
            with self.assertRaises(ValueError):
                bot.normalize_url(url)
    @patch("bot.socket.getaddrinfo")
    def test_private_address_blocked(self, resolve):
        resolve.return_value=[(2,1,6,"",("127.0.0.1",443))]
        with self.assertRaises(ValueError):
            bot.public_ip("anything",443)
    def test_meta(self):
        self.assertEqual(bot.page_flags('<meta name="description" content="a"><meta name="viewport" content="width=device-width">'),[])
        self.assertEqual(bot.page_flags("<html>"),["MISSING_META_DESC","NOT_MOBILE_FRIENDLY"])
    def test_dns(self):
        def lookup(name,typ):
            if typ=="MX": return ["10 mx.example."]
            if name.startswith("_dmarc"): return []
            return ['"v=spf1 " "-all"']
        self.assertEqual(bot.dns_flags("example.com",lookup)[0],["NO_DMARC"])
        def fail(*args): raise OSError("timeout")
        flags,notes=bot.dns_flags("example.com",fail)
        self.assertEqual(flags,[])
        self.assertEqual(len(notes),3)
    def test_no_website(self):
        flags,notes=bot.audit({"website":""},"test")
        self.assertEqual(flags,["NO_WEBSITE"])
        self.assertIn("may exist",notes[0])
    @patch("bot.dns_flags",return_value=(["NO_DMARC"],[]))
    @patch("bot.public_ip",return_value="8.8.8.8")
    @patch("bot.fetch_page",return_value=("https://example.com",200,"text/html","<html></html>"))
    def test_audit_mock(self,*mocks):
        flags,_=bot.audit({"website":"example.com"},"test")
        self.assertEqual(set(flags),{"MISSING_META_DESC","NOT_MOBILE_FRIENDLY","NO_DMARC"})
    @patch("bot.json_request")
    def test_discovery_mock(self, request):
        request.return_value={"elements":[{"type":"node","id":9,"tags":{"name":"Fixture","contact:website":"example.com"}},{"type":"node","id":10,"tags":{}}]}
        result=bot.discover("fixture")
        self.assertEqual(result,[{"id":"node/9","name":"Fixture","website":"example.com"}])
        self.assertIn(b"data=",request.call_args.args[1])
    @patch("bot.json_request")
    @patch.dict(os.environ,{"OPENROUTER_API_KEY":"fixture-not-a-key"})
    def test_ai_success_mock(self, request):
        request.return_value={"choices":[{"message":{"content":json.dumps({"email":"Review possible issues?","whatsapp":"Quick review?"})}}]}
        self.assertEqual(bot.draft({"name":"Fixture","issues":["NO_HTTPS"]},True)["method"],"ai-review-required")
        self.assertEqual(json.loads(request.call_args.args[1])["model"],"openrouter/free")
    def test_deduplicate(self):
        b={"id":"1","name":"Studio","website":"https://www.example.com"}
        self.assertTrue(bot.known({"id":"2","name":"studio","website":"http://example.com"},[b]))
    def test_formula(self):
        self.assertEqual(bot.safe_cell("=1+1"),"'=1+1")
    @patch("bot.json_request",side_effect=OSError("offline"))
    @patch.dict(os.environ,{"OPENROUTER_API_KEY":"fixture-not-a-key"})
    def test_ai_fallback(self,request):
        result=bot.draft({"name":"Example","issues":["NO_HTTPS"]},True)
        self.assertEqual(result["method"],"template")
    @patch("bot.smtplib.SMTP_SSL")
    @patch.dict(os.environ,{"SEND_REPORT":"true"})
    def test_demo_never_emails(self,smtp):
        bot.send_report(Path("unused"),"demo")
        smtp.assert_not_called()
    def test_report_escapes_and_pdf(self):
        rows=[{"name":"<script>x</script>","website":"","issues":["NO_WEBSITE"],"notes":["fixture"]}]
        with tempfile.TemporaryDirectory() as temp:
            target=Path(temp)
            make_report(target,rows,"demo","2026-12-24")
            self.assertIn("&lt;script&gt;",(target/"leads_report.html").read_text())
            self.assertTrue((target/"leads_report.pdf").read_bytes().startswith(b"%PDF"))
    def test_workflow_structure(self):
        w=json.loads((bot.ROOT/"n8n/night-shift-workflow.json").read_text())
        self.assertFalse(w["active"])
        self.assertEqual(w["settings"]["timezone"],"Asia/Kolkata")
        names={n["name"] for n in w["nodes"]}
        for source, connection in w["connections"].items():
            self.assertIn(source,names)
            for dest in connection["main"][0]:
                self.assertIn(dest["node"],names)
        self.assertEqual(len(w["nodes"]),6)

if __name__=="__main__":
    unittest.main()
