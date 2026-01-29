"""PDF export using WeasyPrint."""

from pathlib import Path

from weasyprint import HTML


class PdfExporter:
    """Export HTML to PDF."""

    def export(self, html: str, output_path: Path) -> None:
        """Convert HTML to PDF and save to path."""
        HTML(string=html).write_pdf(output_path)

    def export_bytes(self, html: str) -> bytes:
        """Convert HTML to PDF and return bytes."""
        return HTML(string=html).write_pdf()
