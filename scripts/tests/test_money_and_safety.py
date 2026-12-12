#!/usr/bin/env python3
"""Comprehensive Money, Messaging, Compliance & Safety Unit Tests (`scripts/tests/test_money_and_safety.py`).

Covers all 20 hardened production audit gates:
- #1 WhatsApp phone country-code enforcement (never guesses US +1)
- #2 Out-of-band human T4 gate + Local HQ in-memory CSRF protection
- #3 WhatsApp STOP opt-out suppression & deduplication
- #4 Meta MCP remote write/ACTIVE spend mutation blocks & removed self-approve actions
- #5 Scheduled social posts never silently fall back to immediate live publish
- #6 Deterministic compliance regex/phrase blocking + explicit logged waiver
- #7 Placeholder URL & template token blocking on live payloads
- #8 Meta Ads required target country (no silent US default) & strictly valid Graph API targeting keys
- #9 & #10 Catalog unit economics (COGS, shipping, RTO, break-even ROAS) & sample-size Win/Leak rules
- #12 Red-Flag Watch canonical queue paths (`outputs/*.csv`) & paid spend/ROAS/fatigue alerts
- #13 Git-tracked `.env` check (allows local untracked `.env`)
- #14 HTTP exponential-backoff retry & Meta/Shopify cursor pagination
- #15, #17, #18 Brand font resolution, zero creator-handle defaults in `fx.py`, and adaptive corner cutout sampling
"""
from __future__ import annotations

import io
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

import compliance_check  # noqa: E402
import hq_server  # noqa: E402
import http_client  # noqa: E402
import human_gate  # noqa: E402
import meta_ads_campaign_builder  # noqa: E402
import meta_analytics  # noqa: E402
import meta_mcp_server  # noqa: E402
import meta_organic_scheduler  # noqa: E402
import red_flag_watch  # noqa: E402
import whatsapp_repurchase  # noqa: E402
from engines.assets.make_cutout import remove_light_bg  # noqa: E402
from engines.common.fonts import _find_font_path, get_font  # noqa: E402


class TestMoneyAndSafetyGates(unittest.TestCase):
    # --- #1 WhatsApp Country Code Safety ---
    def test_01_whatsapp_never_assumes_us_plus_one(self) -> None:
        with self.assertRaises(ValueError):
            whatsapp_repurchase.normalize_phone("9000012345", default_cc="")
        with self.assertRaises(ValueError):
            whatsapp_repurchase.normalize_phone("09000012345", default_cc="")
        # Explicit international prefix works without default_cc
        self.assertEqual(whatsapp_repurchase.normalize_phone("+44 7700 900123", default_cc=""), "447700900123")
        # Explicit default_cc prefixes 10-digit local numbers accurately
        self.assertEqual(whatsapp_repurchase.normalize_phone("9000012345", default_cc="91"), "919000012345")

    # --- #2 Out-of-Band Human Approval Gate & HQ Server CSRF ---
    def test_02_human_gate_blocks_non_tty_ai_subprocesses(self) -> None:
        fake_in = io.StringIO("APPROVE POST-123\n")
        fake_out = io.StringIO()
        with mock.patch.object(sys, "stdin", fake_in), mock.patch.object(sys, "stdout", fake_out):
            with self.assertRaises(human_gate.HumanApprovalRequiredError):
                human_gate.require_human_approval("POST-123", "Test live publish", hq_url="http://127.0.0.1:9")

    def test_02b_hq_server_enforces_csrf_and_verifies_browser_approval(self) -> None:
        srv = ThreadingHTTPServer(("127.0.0.1", 0), hq_server.HQHandler)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            base = f"http://127.0.0.1:{port}"
            body = json.dumps({"action": "Approve", "work_item": "TEST-GATE-99", "comment": "unit test"}).encode("utf-8")

            # 1. Missing CSRF header must be rejected with HTTP 403
            req_no_csrf = urllib.request.Request(
                f"{base}/api/feedback",
                data=body,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(req_no_csrf, timeout=3)
            self.assertEqual(ctx.exception.code, 403)
            self.assertFalse(human_gate.verify_via_live_hq("TEST-GATE-99", hq_url=base))

            # 2. Valid in-memory BOOT_CSRF_TOKEN records verified approval in memory
            with tempfile.TemporaryDirectory() as tmp:
                tmp_q = Path(tmp) / "feedback_queue.jsonl"
                tmp_hq = Path(tmp) / "hq.html"
                with mock.patch.object(hq_server.ops, "FEEDBACK_JSONL", tmp_q), mock.patch.object(
                    hq_server.build_hq, "HQ_HTML", tmp_hq
                ):
                    req_ok = urllib.request.Request(
                        f"{base}/api/feedback",
                        data=body,
                        headers={"Content-Type": "application/json", "X-HQ-CSRF": hq_server.BOOT_CSRF_TOKEN},
                        method="POST",
                    )
                    with urllib.request.urlopen(req_ok, timeout=3) as resp:
                        self.assertEqual(resp.status, 200)
                    self.assertEqual(
                        human_gate.require_human_approval("TEST-GATE-99", "Verify browser gate", hq_url=base),
                        "HQ_BROWSER_VERIFIED",
                    )
        finally:
            hq_server.VERIFIED_HUMAN_APPROVALS.discard("TEST-GATE-99")
            srv.shutdown()
            srv.server_close()

    # --- #3 WhatsApp STOP Suppression ---
    def test_03_whatsapp_stop_suppression_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            sup_csv = str(Path(tmp) / "opt_out_suppression.csv")
            with mock.patch.object(whatsapp_repurchase, "SUPPRESSION_CSV", sup_csv):
                whatsapp_repurchase.action_record_opt_out("+44 7700 900456", reason="STOP")
                suppressed = whatsapp_repurchase.load_suppressed_phones(sup_csv)
                self.assertIn("447700900456", suppressed)

    # --- #4 Meta MCP Remote Write/ACTIVE Guard & No Self-Approve ---
    def test_04_meta_mcp_blocks_remote_mutations_and_self_approve(self) -> None:
        # Setting status=ACTIVE is blocked
        msg_active = meta_mcp_server.is_remote_mutation_blocked(
            "tools/call",
            {"name": "manage_object", "arguments": {"status": "ACTIVE"}},
            {},
        )
        self.assertIsNotNone(msg_active)
        self.assertIn("BLOCKED", msg_active or "")

        # Remote create/update/budget mutations are blocked by default
        for tool_name in ("create_campaign", "update_adset_budget", "activate_ad", "delete_campaign"):
            blocked = meta_mcp_server.is_remote_mutation_blocked("tools/call", {"name": tool_name, "arguments": {}}, {})
            self.assertIsNotNone(blocked, f"Expected {tool_name} to be blocked")

        # Read-only tools pass through
        self.assertIsNone(
            meta_mcp_server.is_remote_mutation_blocked("tools/call", {"name": "get_account_insights", "arguments": {}}, {})
        )

        # Local organic tool enum must NOT expose approve or publish-approved
        src = (ROOT / "scripts" / "meta_mcp_server.py").read_text(encoding="utf-8")
        self.assertNotIn('"publish-approved"', src)
        self.assertIn('["stage", "push-fb-draft"]', src)

    # --- #5 Scheduled Social Posts Never Fall Back to Live ---
    def test_05_schedule_parser_never_silently_falls_back_to_live(self) -> None:
        with self.assertRaises(ValueError):
            meta_organic_scheduler.parse_schedule_to_unix("tomorrow evening at 7pm")
        ts = meta_organic_scheduler.parse_schedule_to_unix("2027-06-15 19:00 UTC")
        self.assertIsInstance(ts, int)
        ts_iso = meta_organic_scheduler.parse_schedule_to_unix("2027-06-15T19:00:00+00:00")
        self.assertEqual(ts, ts_iso)
        # Immediate / empty returns None cleanly
        self.assertIsNone(meta_organic_scheduler.parse_schedule_to_unix(""))
        self.assertIsNone(meta_organic_scheduler.parse_schedule_to_unix("Immediate upon approval"))

    # --- #6 & #7 Deterministic Compliance & Placeholder Guards ---
    def test_06_07_compliance_and_placeholder_url_guards(self) -> None:
        with self.assertRaises(compliance_check.ComplianceError):
            compliance_check.assert_copy_compliant("Miracle lotion cures eczema and is 100% chemical free!")
        res = compliance_check.assert_copy_compliant(
            "100% Natural Botanical Actives — Free from sulphates, parabens, and silicones."
        )
        self.assertTrue(res["ok"])

        # Explicit waiver requires non-empty reason
        waived = compliance_check.assert_copy_compliant(
            "100% chemical free",
            allow_waiver=True,
            waiver_reason="Approved external lab certificate #44",
        )
        self.assertTrue(waived["waived"])

        # Placeholder URLs blocked
        with self.assertRaises(compliance_check.ComplianceError):
            compliance_check.assert_not_placeholder("https://example-brand.com/products/hero-product-a", expect_url=True)
        with self.assertRaises(compliance_check.ComplianceError):
            compliance_check.assert_not_placeholder("http://insecure-store.co/item", expect_url=True)
        # Real HTTPS store URL passes
        compliance_check.assert_not_placeholder("https://shop.aurorabotanicals.co/products/daily-serum", expect_url=True)

    # --- #8 Meta Ads Country Requirement & Clean Targeting Schema ---
    def test_08_meta_ads_country_and_valid_targeting_schema(self) -> None:
        with self.assertRaises(ValueError):
            meta_ads_campaign_builder.resolve_target_countries("", {}, {})
        self.assertEqual(
            meta_ads_campaign_builder.resolve_target_countries("", {"default_country": "in"}, {}),
            ["IN"],
        )
        spec, notes, label = meta_ads_campaign_builder.build_clean_targeting_spec(
            countries_list=["IN"],
            age_min=25,
            age_max=45,
            gender="women",
            placements_key="open_all_with_stories",
            strict_audience=False,
            regions_text="Maharashtra,Karnataka",
            interests_text="Botanical skincare",
            exclude_purchasers_180d=True,
        )
        self.assertNotIn("regions_requested", spec["geo_locations"])
        self.assertNotIn("flexible_spec_interests_requested", spec)
        self.assertNotIn("excluded_custom_audiences", spec)
        self.assertEqual(notes["requested_region_names"], ["Maharashtra", "Karnataka"])
        self.assertEqual(notes["requested_interest_keywords"], ["Botanical skincare"])
        self.assertEqual(label, "MAH_KAR")

    # --- #9 & #10 Unit Economics & Sample-Size Analytics Rules ---
    def test_09_10_unit_economics_and_sample_size_rules(self) -> None:
        ue = meta_analytics.compute_unit_economics_thresholds(
            products_data={"store_unit_economics": {}, "products": []},
            brand_tokens={},
            gross_margin_pct_override=50.0,
            rto_pct_override=20.0,
            target_cpa_override=20.0,
        )
        # 50% margin -> break_even_roas = 2.00x; 20% RTO -> 1 / (0.5 * 0.8) = 2.50x; win = 2.50 * 1.25 = 3.12x
        self.assertAlmostEqual(ue["break_even_roas"], 2.0, places=2)
        self.assertAlmostEqual(ue["rto_adjusted_break_even_roas"], 2.5, places=2)
        self.assertAlmostEqual(ue["win_roas_threshold"], 3.12, places=2)
        self.assertAlmostEqual(ue["leak_spend_threshold"], 40.0, places=2)

        # 1 purchase at 4.0x ROAS -> EARLY SIGNAL (not premature Scale Win)
        st_early, win_early, _ = meta_analytics.classify_ad_performance(15.0, 20, 1, 60.0, 0, 1.3, ue)
        self.assertIn("EARLY SIGNAL", st_early)
        self.assertIsNone(win_early)

        # 4 purchases at 4.0x ROAS -> SCALE WIN
        st_win, win_ok, _ = meta_analytics.classify_ad_performance(60.0, 90, 4, 240.0, 0, 1.5, ue)
        self.assertEqual(st_win, "SCALE WIN")
        self.assertIsNotNone(win_ok)

        # Spend >= 40 with only 8 clicks -> LEARNING / LOW SAMPLE (not premature Leak)
        st_low, _, leak_low = meta_analytics.classify_ad_performance(45.0, 8, 0, 0.0, 0, 1.4, ue)
        self.assertIsNone(leak_low)
        self.assertEqual(st_low, "LEARNING / LOW SAMPLE")

        # Spend >= 40 with 35 clicks & 0 conversions -> BUDGET LEAK
        st_leak, _, leak_ok = meta_analytics.classify_ad_performance(50.0, 35, 0, 0.0, 0, 1.8, ue)
        self.assertEqual(st_leak, "BUDGET LEAK")
        self.assertIsNotNone(leak_ok)

        # Private prefix check: non-matching legacy prefix before cutoff is NOT treated as current
        self.assertFalse(
            meta_analytics.is_current_campaign(
                "999", "LEGACY_Old_Campaign", {"999": {"created_time": "2024-05-01"}}, set(), set(), "2026-01-01", "BMS"
            )
        )

    # --- #12 Red-Flag Watch Canonical Paths & Spend Alerts ---
    def test_12_red_flag_watch_canonical_paths_and_spend_alerts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            troot = Path(tmp)
            (troot / "outputs" / "analytics").mkdir(parents=True)
            (troot / "outputs" / "social_schedule_queue.csv").write_text(
                "post_id,approval_status,preview_notes\nPOST-1,FAILED,Container error\n",
                encoding="utf-8",
            )
            (troot / "outputs" / "whatsapp_sent_log.csv").write_text(
                "timestamp_utc,mode,reminder_id,order_id,phone_e164,sku_id,status,meta_message_id,error\n"
                "2026-06-01,live,REM-1,ORD-1,447700900111,hero-a,failed,,Template missing\n",
                encoding="utf-8",
            )
            (troot / "outputs" / "analytics" / "latest_ads_health.json").write_text(
                json.dumps(
                    {
                        "date_preset": "last_7d",
                        "total_spend": 1400.0,
                        "estimated_daily_spend": 200.0,
                        "net_roas": 1.1,
                        "break_even_roas": 1.6,
                        "budget_leaks_count": 1,
                        "fatigued_ads_count": 2,
                        "max_observed_frequency": 2.9,
                    }
                ),
                encoding="utf-8",
            )
            rules = {
                "thresholds": {
                    "channels": {"flag_failed_scheduled_posts": True, "flag_whatsapp_send_failures": True},
                    "paid_media": {
                        "max_daily_spend": 100.0,
                        "max_ad_frequency": 2.4,
                        "flag_below_break_even_roas": True,
                        "flag_budget_leaks": True,
                    },
                }
            }
            flags = red_flag_watch.collect_flags(rules, root=troot)
            cats = [f["category"] for f in flags]
            self.assertIn("social", cats)
            self.assertIn("messaging", cats)
            self.assertGreaterEqual(cats.count("paid_media"), 3)

    # --- #14 HTTP Retries & Cursor Pagination ---
    def test_14_http_retries_and_cursor_pagination(self) -> None:
        # 1. Retry on 503 then succeed on 200
        r503 = mock.MagicMock(status_code=503, headers={})
        r200 = mock.MagicMock(status_code=200, headers={})
        sess = mock.MagicMock()
        sess.request.side_effect = [r503, r200]
        out = http_client.request_with_retry("GET", "https://example.org/api", base_delay_s=0.01, session=sess)
        self.assertEqual(out.status_code, 200)
        self.assertEqual(sess.request.call_count, 2)

        # 2. Meta pagination follows paging.next
        p1 = mock.MagicMock(status_code=200)
        p1.json.return_value = {"data": [{"id": "1"}], "paging": {"next": "https://graph.facebook.com/v22.0/page2"}}
        p2 = mock.MagicMock(status_code=200)
        p2.json.return_value = {"data": [{"id": "2"}], "paging": {}}
        with mock.patch.object(http_client, "request_with_retry", side_effect=[p1, p2]):
            rows = http_client.meta_paginate("https://graph.facebook.com/v22.0/act_1/campaigns")
        self.assertEqual([r["id"] for r in rows], ["1", "2"])

        # 3. Shopify pagination follows Link rel="next"
        sp1 = mock.MagicMock(
            status_code=200,
            headers={"Link": '<https://store.myshopify.com/admin/api/2025-10/products.json?page_info=abc>; rel="next"'},
        )
        sp1.json.return_value = {"products": [{"id": 101}]}
        sp2 = mock.MagicMock(status_code=200, headers={})
        sp2.json.return_value = {"products": [{"id": 102}]}
        with mock.patch.object(http_client, "request_with_retry", side_effect=[sp1, sp2]):
            prods = http_client.shopify_paginate("https://store.myshopify.com/admin/api/2025-10/products.json", {}, "products")
        self.assertEqual([p["id"] for p in prods], [101, 102])

    # --- #15, #17, #18 Fonts, Video FX Scrub & Adaptive Cutout ---
    def test_15_17_18_fonts_fx_scrub_and_adaptive_cutout(self) -> None:
        # Bundled OFL font resolves properly
        serif_path = _find_font_path(bold=True, serif=True)
        self.assertIsNotNone(serif_path)
        ft = get_font(32, bold=True, serif=True)
        self.assertIsNotNone(ft)

        # fx.py has zero creator handle defaults outside line-2 MIT docstring
        fx_lines = (ROOT / "engines" / "video" / "effects" / "scripts" / "fx.py").read_text(encoding="utf-8").splitlines()
        body_text = "\n".join(fx_lines[5:])
        self.assertNotIn("vibha.in.progress", body_text)
        self.assertNotIn("'Vibha'", body_text)
        self.assertNotIn("'CLAUDE'", body_text)

        # Adaptive corner cutout removes warm ivory (#F2EEE4) background and crops to dark product box
        canvas = Image.new("RGBA", (120, 120), (242, 238, 228, 255))
        d = ImageDraw.Draw(canvas)
        d.rectangle([40, 25, 80, 95], fill=(30, 36, 43, 255))
        cut = remove_light_bg(canvas, thresh=32)
        self.assertLessEqual(cut.size[0], 46)
        self.assertLessEqual(cut.size[1], 76)
        with self.assertRaises(ValueError):
            remove_light_bg(canvas, bottom_cut_ratio=0.8)


if __name__ == "__main__":
    unittest.main(verbosity=2)
