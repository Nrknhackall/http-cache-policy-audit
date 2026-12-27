import unittest
from http_cache_policy_audit import split_directives, summarize

class CacheTests(unittest.TestCase):
    def test_restrictions_and_max_age(self):
        result = summarize("Cache-Control: private, no-store, max-age=60\nVary: Accept-Encoding")
        self.assertTrue(result["private"])
        self.assertTrue(result["noStore"])
        self.assertEqual(result["sharedMaxAgeSeconds"], 60)
        self.assertEqual(result["vary"], "Accept-Encoding")
    def test_s_maxage_precedence(self):
        self.assertEqual(summarize("Cache-Control: max-age=10, s-maxage=20")["sharedMaxAgeSeconds"], 20)
    def test_quoted_comma(self):
        self.assertEqual(split_directives('foo="a,b", max-age=5'), ['foo="a,b"', 'max-age=5'])
    def test_escaped_quote_does_not_end_quoted_comma(self):
        value = r'foo="a\",b", max-age=5'
        self.assertEqual(split_directives(value), [r'foo="a\",b"', 'max-age=5'])
    def test_duplicate_directive(self):
        self.assertEqual(summarize("Cache-Control: max-age=1, max-age=2")["duplicateDirectives"], ["max-age"])
    def test_invalid_header_line(self):
        with self.assertRaises(ValueError): summarize("not a header")
    def test_valid_expires(self):
        self.assertTrue(summarize("Expires: Wed, 21 Oct 2015 07:28:00 GMT")["expiresIso"].startswith("2015-10-21"))

if __name__ == "__main__": unittest.main()
