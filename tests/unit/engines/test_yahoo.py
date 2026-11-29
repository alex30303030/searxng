# SPDX-License-Identifier: AGPL-3.0-or-later
"""Yahoo engine: soft_max_redirects regression tests (Phase 4b).

D1 evidence: a geo/consent chain of 3 hops was flagged on every request because
the soft limit was hardcoded to 1 (old searx/engines/yahoo.py:201); the check
lives in searx/search/processors/online.py:210-221 and is log-only
(secondary=True) — it never blocks the response.
"""
from searx.engines import yahoo
from searx.search.processors.online import default_request_params
from tests import SearxTestCase

class TestYahooSoftMaxRedirects(SearxTestCase):
    def _params(self):
        params = default_request_params()
        # keys the processor adds before engine.request() (online.py:132-164, 141)
        params.update({"language": "en-US", "pageno": 1, "time_range": None, "safesearch": 0})
        return params

    def test_request_sets_expected_soft_limit(self):
        params = self._params()
        yahoo.request("curl_cffi", params)
        self.assertEqual(params["soft_max_redirects"], 5)
        self.assertTrue(params["allow_redirects"])

    def test_soft_limit_is_settings_overridable(self):
        original = yahoo.soft_max_redirects
        try:
            yahoo.soft_max_redirects = 8  # simulates settings.yml name-merge setattr (load_engine)
            params = self._params()
            yahoo.request("curl_cffi", params)
            self.assertEqual(params["soft_max_redirects"], 8)
        finally:
            yahoo.soft_max_redirects = original
