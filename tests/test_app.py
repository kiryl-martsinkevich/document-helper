"""Tests for Gradio app."""

from document_helper.app import create_app


def test_create_app():
    """App creates Gradio Blocks interface."""
    import gradio as gr

    app = create_app()

    assert isinstance(app, gr.Blocks)
