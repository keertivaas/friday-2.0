"""
FRIDAY 2.0 - Email Audio Attachment Test Suite
Verifies:
  1. EmailService attaches MP3 audio attachments into MIME multipart payload
  2. Fallback behavior when audio is absent
  3. Header audio indicator rendered in HTML briefing
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from friday.outputs.email_service import EmailService
from friday.synthesis.synthesizer import BriefingSynthesizer
from friday.config import DATA_DIR

class TestEmailAudioAttachment(unittest.TestCase):

    def setUp(self):
        self.sample_briefing = {
            "id": "morning_test",
            "type": "morning",
            "title": "Morning Executive Brief — 15 Nov 2026",
            "summary": "Sample briefing summary for audio attachment test.",
            "html_content": "<html><body><h1>Briefing</h1></body></html>"
        }

    def test_01_email_without_audio(self):
        """Verifies email constructs valid multipart payload even without audio."""
        with patch("smtplib.SMTP") as mock_smtp, \
             patch("friday.outputs.email_service.SMTP_USER", "test@example.com"), \
             patch("friday.outputs.email_service.SMTP_PASS", "testpass"), \
             patch("friday.outputs.email_service.NOTIFICATION_EMAIL", "recipient@example.com"):
            
            mock_server = MagicMock()
            mock_smtp.return_value.__enter__.return_value = mock_server

            success = EmailService.send_briefing(self.sample_briefing)
            self.assertTrue(success)

            # Check that sendmail was called
            self.assertTrue(mock_server.sendmail.called)
            sent_msg = mock_server.sendmail.call_args[0][2]
            self.assertIn("Content-Type: multipart/mixed", sent_msg)
            self.assertIn("Content-Type: multipart/alternative", sent_msg)
            self.assertIn("Content-Type: text/plain", sent_msg)
            self.assertIn("Content-Type: text/html", sent_msg)
            print("[OK] Email without audio sent successfully with multipart structure.")

    def test_02_email_with_mp3_attachment(self):
        """Verifies email properly attaches MP3 audio file with MIMEBase base64 encoding."""
        # Create a dummy test audio file
        test_audio_path = DATA_DIR / "test_podcast.mp3"
        test_audio_path.write_bytes(b"ID3\x03\x00\x00\x00\x00\x00\x00DUMMY_MP3_STREAM_BYTES_FOR_UNIT_TEST")

        try:
            with patch("smtplib.SMTP") as mock_smtp, \
                 patch("friday.outputs.email_service.SMTP_USER", "test@example.com"), \
                 patch("friday.outputs.email_service.SMTP_PASS", "testpass"), \
                 patch("friday.outputs.email_service.NOTIFICATION_EMAIL", "recipient@example.com"):
                
                mock_server = MagicMock()
                mock_smtp.return_value.__enter__.return_value = mock_server

                success = EmailService.send_briefing(self.sample_briefing, audio_path=str(test_audio_path))
                self.assertTrue(success)

                # Inspect sent MIME message
                sent_msg = mock_server.sendmail.call_args[0][2]
                self.assertIn("Content-Type: multipart/mixed", sent_msg)
                self.assertIn("Content-Type: audio/mpeg", sent_msg)
                self.assertIn('Content-Disposition: attachment; filename="test_podcast.mp3"', sent_msg)
                print("[OK] Direct MP3 email attachment verified: audio/mpeg with attachment Content-Disposition.")
        finally:
            if test_audio_path.exists():
                test_audio_path.unlink()

    def test_03_html_header_audio_badge(self):
        """Verifies the HTML template includes the audio podcast badge."""
        html = BriefingSynthesizer.format_html_briefing(self.sample_briefing)
        self.assertIn("MP3 Attached", html)
        print("[OK] HTML briefing header includes audio podcast indicator pill.")

if __name__ == "__main__":
    unittest.main()
