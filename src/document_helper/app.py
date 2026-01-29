"""Gradio UI for document compliance checker."""

import tempfile
from pathlib import Path

import gradio as gr

from document_helper.config import Config
from document_helper.parsers import parse_file
from document_helper.compliance import ComplianceChecker, ComplianceReport, Issue
from document_helper.llm import LLMClient, build_system_prompt
from document_helper.export import AnnotationRenderer, PdfExporter, MarkdownExporter


class AppState:
    """Session state for the app."""

    def __init__(self):
        self.config = Config.from_env()
        self.template = None
        self.document = None
        self.report: ComplianceReport | None = None
        self.chat_history: list[dict] = []


def create_app() -> gr.Blocks:
    """Create the Gradio app."""
    state = AppState()
    renderer = AnnotationRenderer()
    pdf_exporter = PdfExporter()
    md_exporter = MarkdownExporter()

    def analyze(template_file, document_file):
        """Analyze document against template."""
        if not template_file or not document_file:
            return "<p>Please upload both template and document.</p>", None

        try:
            state.template = parse_file(Path(template_file.name))
            state.document = parse_file(Path(document_file.name))

            checker = ComplianceChecker(state.config)
            state.report = checker.check(state.template, state.document)

            html = renderer.render(state.document, state.report.issues)

            status = f"Status: {state.report.overall_status.upper()} | "
            status += f"Structural: {state.report.structural_score:.0%} | "
            status += f"Semantic: {state.report.semantic_score:.0%}"

            return html, status
        except Exception as e:
            return f"<p>Error: {str(e)}</p>", "Error during analysis"

    def chat(message, history):
        """Handle chat messages."""
        if not state.template or not state.document or not state.report:
            return "Please upload and analyze documents first."

        try:
            client = LLMClient(state.config)
            system_prompt = build_system_prompt(
                state.template,
                state.document,
                state.report.issues,
            )

            messages = []
            for h in history:
                messages.append({"role": "user", "content": h[0]})
                if h[1]:
                    messages.append({"role": "assistant", "content": h[1]})
            messages.append({"role": "user", "content": message})

            response = client.chat(messages, system_prompt)
            return response
        except Exception as e:
            return f"Error: {str(e)}"

    def export_pdf():
        """Export annotated document as PDF."""
        if not state.document or not state.report:
            return None

        html = renderer.render(state.document, state.report.issues)

        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            path = Path(f.name)

        pdf_exporter.export(html, path)
        return str(path)

    def export_markdown():
        """Export document as Markdown."""
        if not state.document or not state.report:
            return None

        md = md_exporter.export(
            state.document,
            state.report.issues,
            include_annotations=True,
        )

        with tempfile.NamedTemporaryFile(
            suffix=".md", delete=False, mode="w"
        ) as f:
            f.write(md)
            return f.name

    with gr.Blocks(title="Document Compliance Checker") as app:
        gr.Markdown("# Document Compliance Checker")
        gr.Markdown("Upload a template and document to check compliance.")

        with gr.Row():
            template_input = gr.File(label="Upload Template", file_types=[".pdf", ".docx", ".md"])
            document_input = gr.File(label="Upload Document", file_types=[".pdf", ".docx", ".md"])

        analyze_btn = gr.Button("Analyze", variant="primary")

        status_text = gr.Textbox(label="Status", interactive=False)

        annotated_view = gr.HTML(label="Annotated Document")

        with gr.Row():
            pdf_btn = gr.Button("Export PDF")
            md_btn = gr.Button("Export Markdown")

        pdf_output = gr.File(label="PDF Download", visible=False)
        md_output = gr.File(label="Markdown Download", visible=False)

        gr.Markdown("## Chat")
        chatbot = gr.ChatInterface(
            chat,
            examples=[
                "What are the main issues?",
                "How can I fix the Methods section?",
                "Rewrite the introduction to match the template.",
            ],
        )

        # Wire up events
        analyze_btn.click(
            analyze,
            inputs=[template_input, document_input],
            outputs=[annotated_view, status_text],
        )

        pdf_btn.click(
            export_pdf,
            outputs=[pdf_output],
        ).then(
            lambda: gr.update(visible=True),
            outputs=[pdf_output],
        )

        md_btn.click(
            export_markdown,
            outputs=[md_output],
        ).then(
            lambda: gr.update(visible=True),
            outputs=[md_output],
        )

    return app


def main():
    """Run the app."""
    app = create_app()
    app.launch()


if __name__ == "__main__":
    main()
