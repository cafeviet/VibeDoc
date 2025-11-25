"""
VibeDoc - AI Product Manager & Architect
Main Gradio Application Entry Point

This is the refactored main application file that imports from modular components.
"""

import gradio as gr
import logging
import json
from typing import Tuple

# Import configuration
from config import config

# Import modular components
from export_manager import export_manager
from prompt_optimizer import prompt_optimizer
from explanation_manager import explanation_manager, ProcessingStage
from plan_editor import plan_editor

# Import new modular functions
from validation_utils import validate_input, validate_url
from mcp_service import fetch_external_knowledge, get_mcp_status_display
from content_processor import (
    validate_and_fix_content,
    calculate_quality_score,
    fix_mermaid_syntax,
    enhance_mermaid_blocks,
    validate_and_clean_links,
    enhance_real_links,
    fix_date_consistency,
    fix_formatting_issues
)
from ai_generator import generate_development_plan
from ui_handlers import (
    extract_prompts_section,
    create_temp_markdown_file,
    enable_plan_editing,
    generate_edit_interface,
    update_section_content,
    get_edit_history,
    reset_plan_edits,
    fix_links_for_new_window,
    format_response,
    enhance_prompts_display,
    clean_prompts_for_copy,
    enhance_markdown_structure
)

# Configure logging
logging.basicConfig(
    level=getattr(logging, config.log_level),
    format=config.log_format
)
logger = logging.getLogger(__name__)

# API configuration (needed for some modules)
API_KEY = config.ai_model.api_key
API_URL = config.ai_model.api_url

# Application initialization
logger.info("🚀 VibeDoc: Your AI Product Manager & Architect")
logger.info("📦 Version: 2.0.0 | Open Source Edition (Modular)")
logger.info(f"📊 Configuration: {json.dumps(config.get_config_summary(), ensure_ascii=False, indent=2)}")

# Validate configuration
config_errors = config.validate_config()
if config_errors:
    for key, error in config_errors.items():
        logger.warning(f"⚠️ Configuration Warning {key}: {error}")


# ============================================================================
# UI Callback Functions
# ============================================================================

def get_processing_explanation() -> str:
    """Get detailed explanation of the processing flow"""
    return explanation_manager.get_processing_explanation()


def show_explanation() -> Tuple[str, str, str]:
    """Show processing flow explanation"""
    explanation = get_processing_explanation()
    return (
        gr.update(visible=False),  # Hide plan_output
        gr.update(value=explanation, visible=True),  # Show process_explanation
        gr.update(visible=True)   # Show hide_explanation_btn
    )


def hide_explanation() -> Tuple[str, str, str]:
    """Hide processing flow explanation"""
    return (
        gr.update(visible=True),   # Show plan_output
        gr.update(visible=False),  # Hide process_explanation
        gr.update(visible=False)   # Hide hide_explanation_btn
    )


def optimize_user_idea(user_idea: str) -> Tuple[str, str]:
    """
    Optimize user's idea description

    Args:
        user_idea: User's original input

    Returns:
        Tuple[str, str]: (optimized description, optimization info)
    """
    if not user_idea or not user_idea.strip():
        return "", "❌ Please enter your product idea first!"

    # Call prompt optimizer
    success, optimized_idea, suggestions = prompt_optimizer.optimize_user_input(user_idea)

    if success:
        optimization_info = f"""
## ✨ Idea Optimization Successful!

**🎯 Optimization Suggestions:**
{suggestions}

**💡 Tip:** The optimized description is more detailed and professional, which will help generate higher quality development plans. You can:
- Use the optimized description directly to generate a plan
- Manually adjust the optimization results as needed
- Click "Re-optimize" to get different optimization suggestions
"""
        return optimized_idea, optimization_info
    else:
        return user_idea, f"⚠️ Optimization failed: {suggestions}"


def generate_plan_wrapper(user_idea: str, reference_url: str = "") -> Tuple[str, str, str]:
    """
    Wrapper function for generate_development_plan with injected dependencies

    Args:
        user_idea: User's product idea
        reference_url: Optional reference URL

    Returns:
        Tuple[str, str, str]: (plan_content, prompts, temp_file)
    """
    return generate_development_plan(
        user_idea=user_idea,
        reference_url=reference_url,
        API_KEY=API_KEY,
        API_URL=API_URL,
        explanation_manager=explanation_manager,
        ProcessingStage=ProcessingStage,
        validate_and_fix_content_func=validate_and_fix_content,
        format_response_func=format_response,
        extract_prompts_section_func=extract_prompts_section,
        create_temp_markdown_file_func=create_temp_markdown_file
    )


# ============================================================================
# Main Gradio Interface
# ============================================================================

def create_gradio_interface():
    """Create and configure the Gradio interface"""

    with gr.Blocks(
        title="VibeDoc - AI Product Manager & Architect",
        theme=gr.themes.Soft(),
        css="""
        .gradio-container {
            max-width: 1400px !important;
        }
        """
    ) as app:

        gr.Markdown("""
        # 🚀 VibeDoc: Your AI Product Manager & Architect

        Transform your product ideas into complete development plans in 60-180 seconds
        """)

        with gr.Tabs():
            # ===== Tab 1: Generate Development Plan =====
            with gr.Tab("Generate Development Plan"):
                with gr.Row():
                    with gr.Column(scale=1):
                        user_idea_input = gr.Textbox(
                            label="📝 Product Idea",
                            placeholder="Enter your product idea (e.g., 'Build a fitness tracking mobile app with AI-powered workout recommendations')",
                            lines=8,
                            max_lines=20
                        )

                        reference_url_input = gr.Textbox(
                            label="🔗 Reference Link (Optional)",
                            placeholder="Optional: Add reference documentation URL",
                            lines=1
                        )

                        with gr.Row():
                            optimize_btn = gr.Button("✨ Optimize Idea", variant="secondary", size="sm")
                            generate_btn = gr.Button("🚀 Generate Plan", variant="primary", size="lg")

                        optimization_output = gr.Markdown(label="Optimization Result", visible=False)

                    with gr.Column(scale=2):
                        plan_output = gr.Markdown(
                            label="📋 Generated Development Plan",
                            value="Click 'Generate Plan' button to start generating...",
                            visible=True
                        )

                        process_explanation = gr.Markdown(
                            label="🔍 Processing Details",
                            visible=False
                        )

                        with gr.Row():
                            show_process_btn = gr.Button("🔍 View Processing Details", size="sm")
                            hide_process_btn = gr.Button("✖️ Hide Processing Details", size="sm", visible=False)
                            export_format = gr.Dropdown(
                                choices=export_manager.get_supported_formats(),
                                value="markdown",
                                label="Export Format",
                                scale=1
                            )
                            export_btn = gr.Button("📥 Export", variant="secondary", size="sm")

                        download_file = gr.File(label="📁 Download File", visible=False)

            # ===== Tab 2: AI Coding Prompts =====
            with gr.Tab("AI Coding Prompts"):
                gr.Markdown("""
                ## 🤖 AI Coding Prompts

                Extract ready-to-use AI coding prompts from your generated development plan.
                These prompts can be used with Claude, ChatGPT, GitHub Copilot, or Cursor.
                """)

                prompts_display = gr.Markdown(
                    label="AI Coding Prompts",
                    value="Generate a development plan first to see AI coding prompts here."
                )

                copy_prompts_btn = gr.Button("📋 Copy All Prompts", variant="primary")

            # ===== Tab 3: Plan Editor =====
            with gr.Tab("Plan Editor"):
                gr.Markdown("""
                ## ✏️ Plan Editor

                Edit and customize your generated development plan section by section.
                """)

                editor_output = gr.HTML(label="Edit Interface")

                with gr.Row():
                    section_id_input = gr.Textbox(label="Section ID", visible=False)
                    section_content_input = gr.Textbox(label="New Content", lines=10, visible=False)
                    save_edit_btn = gr.Button("💾 Save Edit", visible=False)

                edit_history = gr.Markdown(label="Edit History")
                reset_btn = gr.Button("🔄 Reset All Edits", variant="secondary")

            # ===== Tab 4: Help =====
            with gr.Tab("Help & Instructions"):
                gr.Markdown("""
                ## 📖 How to Use VibeDoc

                ### Step 1: Enter Your Product Idea
                Describe your product idea in the input box. Be as specific as possible about:
                - What problem does it solve?
                - Who are the target users?
                - What are the core features?

                ### Step 2: Optional - Add Reference Link
                If you have technical documentation or reference materials, add the URL.
                VibeDoc will fetch relevant information via MCP services.

                ### Step 3: Optimize (Optional)
                Click "Optimize Idea" to enhance your description with AI assistance.

                ### Step 4: Generate Plan
                Click "Generate Plan" and wait 60-180 seconds for AI to generate:
                - Product Overview
                - Technical Solution
                - Development Plan
                - Deployment Strategy
                - Growth Strategy
                - AI Coding Prompts

                ### Step 5: Export & Use
                Export your plan in multiple formats:
                - Markdown (.md) - Best for version control
                - HTML (.html) - For web display
                - Word (.docx) - For business documents
                - PDF (.pdf) - For formal presentations

                ### Tips:
                - 💡 Be specific about your requirements
                - 🔗 Use reference links for better context
                - ✨ Try the optimization feature for better results
                - 📝 Edit the plan after generation if needed

                ---

                **Need Help?** Visit our [GitHub Repository](https://github.com/JasonRobertDestiny/VibeDoc)
                """)

        # ===== Event Handlers =====

        # Optimize idea
        optimize_btn.click(
            fn=optimize_user_idea,
            inputs=[user_idea_input],
            outputs=[user_idea_input, optimization_output]
        ).then(
            fn=lambda: gr.update(visible=True),
            outputs=[optimization_output]
        )

        # Generate plan
        generate_btn.click(
            fn=generate_plan_wrapper,
            inputs=[user_idea_input, reference_url_input],
            outputs=[plan_output, prompts_display, download_file]
        )

        # Show/hide processing details
        show_process_btn.click(
            fn=show_explanation,
            outputs=[plan_output, process_explanation, hide_process_btn]
        )

        hide_process_btn.click(
            fn=hide_explanation,
            outputs=[plan_output, process_explanation, hide_process_btn]
        )

        # Export plan
        def export_plan(plan_content, export_format):
            """Export plan to selected format"""
            if not plan_content or plan_content == "Click 'Generate Plan' button to start generating...":
                return gr.update(visible=False)

            try:
                file_path, filename = export_manager.export(
                    content=plan_content,
                    format=export_format,
                    metadata={'title': 'Development Plan'}
                )
                return gr.update(value=file_path, visible=True)
            except Exception as e:
                logger.error(f"Export failed: {e}")
                return gr.update(visible=False)

        export_btn.click(
            fn=export_plan,
            inputs=[plan_output, export_format],
            outputs=[download_file]
        )

        # Copy prompts
        def copy_prompts_handler(prompts_content):
            """Handle copy prompts action"""
            clean_prompts = clean_prompts_for_copy(prompts_content)
            return gr.update(value=f"```\n{clean_prompts}\n```")

        copy_prompts_btn.click(
            fn=copy_prompts_handler,
            inputs=[prompts_display],
            outputs=[prompts_display]
        )

        # Enable plan editing
        def enable_editing_handler(plan_content):
            """Enable plan editing"""
            if not plan_content or plan_content == "Click 'Generate Plan' button to start generating...":
                return gr.update(value="<p>Generate a plan first</p>")

            return enable_plan_editing(plan_content)

        # Auto-enable editing when switching to editor tab
        # (This would require more complex tab switching logic)

    return app


# ============================================================================
# Application Entry Point
# ============================================================================

if __name__ == "__main__":
    app = create_gradio_interface()

    app.launch(
        server_name="0.0.0.0",
        server_port=config.port,
        share=False,
        show_error=True
    )
