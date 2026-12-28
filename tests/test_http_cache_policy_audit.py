import unittest
from http_cache_policy_audit import parse_headers, split_directives, summarize

class CacheTests(unittest.TestCase):
    def test_restrictions_and_max_age(self):
        result = summarize("Cache-Control: private, no-store, max-age=60\nVary: Accept-Encoding")
        self.assertTrue(result["private"])
        self.assertTrue(result["noStore"])
        self.assertEqual(result["sharedMaxAgeSeconds"], 60)
        self.assertEqual(result["vary"], "Accept-Encoding")
    def test_s_maxage_precedence(self):
        self.assertEqual(summarize("Cache-Control: max-age=10, s-maxage=20")["sharedMaxAgeSeconds"], 20)
    def test_delta_seconds_requires_ascii_digits(self):
        for value in ("-5", "+5", "1_000", "١٠"):
            with self.subTest(value=value):
                result = summarize(f"Cache-Control: max-age={value}")
                self.assertIsNone(result["sharedMaxAgeSeconds"])
                self.assertEqual(result["directives"]["max-age"], [value])
        for value, expected in (("0", 0), ("005", 5), ("60", 60)):
            with self.subTest(value=value):
                self.assertEqual(
                    summarize(f"Cache-Control: max-age={value}")["sharedMaxAgeSeconds"],
                    expected,
                )
    def test_quoted_comma(self):
        self.assertEqual(split_directives('foo="a,b", max-age=5'), ['foo="a,b"', 'max-age=5'])
    def test_escaped_quote_does_not_end_quoted_comma(self):
        value = r'foo="a\",b", max-age=5'
        self.assertEqual(split_directives(value), [r'foo="a\",b"', 'max-age=5'])
    def test_duplicate_directive(self):
        self.assertEqual(summarize("Cache-Control: max-age=1, max-age=2")["duplicateDirectives"], ["max-age"])
    def test_invalid_header_line(self):
        with self.assertRaises(ValueError): summarize("not a header")
    def test_field_name_must_be_an_http_token(self):
        for line in (
            ": value",
            "Cache Control: value",
            "Cache-Control : value",
            "X-Ünicode: value",
        ):
            with self.subTest(line=line), self.assertRaises(ValueError):
                summarize(line)
        self.assertEqual(summarize("Cache-Control: max-age=5")["sharedMaxAgeSeconds"], 5)
        self.assertEqual(
            summarize("X!#$%&'*+-.^_`|~: okay\nCache-Control: max-age=7")["sharedMaxAgeSeconds"],
            7,
        )
    def test_valid_expires(self):
        self.assertTrue(summarize("Expires: Wed, 21 Oct 2015 07:28:00 GMT")["expiresIso"].startswith("2015-10-21"))
    def test_unicode_line_separator_stays_in_header_value(self):
        text = "Cache-Control: max-age=60" + chr(0x2028) + "Cache-Control: no-store"
        headers = parse_headers(text)
        self.assertEqual(headers["cache-control"], "max-age=60" + chr(0x2028) + "Cache-Control: no-store")
        self.assertFalse(summarize(text)["noStore"])

if __name__ == "__main__": unittest.main()
