"""Source parser regressions use synthetic PDF page text and no network."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from scripts.collect_disclosures import fetch, require_periods, techcombank, vib_history, vpbank


SYNTHETIC_DATES = ("2025-12-31", "2025-06-30")


class DisclosureImportTests(TestCase):
    def test_prose_dates_do_not_verify_a_column_header(self):
        with self.assertRaisesRegex(ValueError, "expected report columns"):
            require_periods("fixture", "As at 31 Dec 2025, compared with 30 Jun 2025.", SYNTHETIC_DATES)

    def test_vpbank_does_not_use_earlier_correct_chart_to_label_reversed_table(self):
        page = "\n".join((
            "Earlier chart    30 Jun 2026    31 Dec 2025",
            "Table 3: Capital Adequacy    31 Dec 2025    30 Jun 2026",
            "A Total Risk Weighted Assets    400    400    500    500",
        ))
        with patch("scripts.collect_disclosures.read_pages", return_value={7: page}):
            with self.assertRaisesRegex(ValueError, "vpq2: expected report columns"):
                list(vpbank("vpq2", b"", "fixture"))

    def test_techcombank_validates_capital_page_not_just_ratio_page(self):
        capital = "Item    30/06/2025    31/12/2025\nCapital    40    40    50    50"
        ratio = "Item    31/12/2025    30/06/2025\nA Credit risk weighted assets    400    400    500    500"
        with patch("scripts.collect_disclosures.read_pages", return_value={5: capital, 6: ratio}):
            with self.assertRaisesRegex(ValueError, "tcb25: expected report columns"):
                list(techcombank("tcb25", b"", "fixture"))

    def test_vib_requires_an_ordered_header_on_each_continuation_page(self):
        page5 = "31/12/2025    30/06/2025"
        page6 = "30/06/2025    31/12/2025"
        with patch("scripts.collect_disclosures.read_pages", return_value={5: page5, 6: page6}):
            with self.assertRaisesRegex(ValueError, "vib25: expected report columns"):
                list(vib_history("vib25", b"", "fixture"))

    def test_known_header_layouts(self):
        for line in ("Table 3    31 Dec 2025    30 Jun 2025", "31/12/2025    30/06/2025"):
            require_periods("fixture", line, SYNTHETIC_DATES)

    def test_truncated_cached_pdf_is_not_a_new_transcription(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            pdf = folder / "fixture.pdf"
            pdf.write_bytes(b"%PDF-1.4\n")
            with self.assertRaisesRegex(ValueError, "incomplete PDF"):
                fetch("fixture", folder)
