"""
UI Handlers Module

This module contains all UI callback functions for the Gradio interface,
including prompt extraction, markdown file creation, plan editing, and content formatting.

Functions:
    - extract_prompts_section(): Extract AI coding prompts from content
    - create_temp_markdown_file(): Create temporary markdown file
    - enable_plan_editing(): Enable plan editing functionality
    - generate_edit_interface(): Generate edit interface HTML
    - _html_escape(): HTML escape function
    - get_section_type_emoji(): Get emoji for section type
    - update_section_content(): Update section content
    - get_edit_history(): Get edit history
    - reset_plan_edits(): Reset all edits
    - fix_links_for_new_window(): Fix links to open in new window
    - format_response(): Format AI response
    - enhance_prompts_display(): Enhance prompts display
    - clean_prompts_for_copy(): Clean prompts for copying
    - enhance_markdown_structure(): Enhance markdown structure
"""

import re
import html
import tempfile
import os
import logging
from datetime import datetime
from typing import Tuple, List, Dict

# Configure logging
logger = logging.getLogger(__name__)


def extract_prompts_section(content: str) -> str:
    """Extract AI coding prompts section from complete content"""
    # 分割内容，查找AI Coding Prompts部分
    parts = content.split('# AI Programming Assistant Prompts')

    if len(parts) >= 2:
        prompts_content = '# AI Programming Assistant Prompts' + parts[1]
        # 清理和Format化Prompt内容，移除HTML标签以便复制
        clean_prompts = clean_prompts_for_copy(prompts_content)
        return clean_prompts
    else:
        # 如果没有找到明确的Prompt部分，尝试其他关键词
        lines = content.split('\n')
        prompts_section = []
        in_prompts_section = False

        for line in lines:
            if any(keyword in line for keyword in ['Programming Prompts', 'Programming assistant', 'Prompt', 'AI assistant']):
                in_prompts_section = True
            if in_prompts_section:
                prompts_section.append(line)

        return '\n'.join(prompts_section) if prompts_section else "Not找到Programming Prompts部分"


def create_temp_markdown_file(content: str) -> str:
    """Create temporary markdown file"""
    try:
        # Create temporary file using safer method
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.md',
            delete=False,
            encoding='utf-8'
        ) as temp_file:
            temp_file.write(content)
            temp_file_path = temp_file.name

        # Verify if file was created successfully
        if os.path.exists(temp_file_path):
            logger.info(f"✅ Successfully created temporary file: {temp_file_path}")
            return temp_file_path
        else:
            logger.warning("⚠️ Temporary file does not exist after creation")
            return ""

    except PermissionError as e:
        logger.error(f"❌ Permission error, unable to create temporary file: {e}")
        return ""
    except Exception as e:
        logger.error(f"❌ Failed to create temporary file: {e}")
        return ""


def enable_plan_editing(plan_content: str, plan_editor) -> Tuple[str, str]:
    """Enable plan editing functionality"""
    try:
        # Parse plan content
        sections = plan_editor.parse_plan_content(plan_content)
        editable_sections = plan_editor.get_editable_sections()

        # Generate edit interface HTML
        edit_interface = generate_edit_interface(editable_sections)

        # Generate edit summary
        summary = plan_editor.get_edit_summary()
        edit_summary = f"""
## 📝 Plan Edit Mode Enabled

**📊 Edit Statistics**：
- Total sections：{summary['total_sections']}
- Editable sections：{summary['editable_sections']}
- Already edited sections：{summary['edited_sections']}

**💡 Editing Instructions**：
- Click on sections below to edit
- System will automatically save edit history
- Can restore to original version anytime

---
"""

        return edit_interface, edit_summary

    except Exception as e:
        logger.error(f"Failed to enable editing: {str(e)}")
        return "", f"❌ Failed to enable editing: {str(e)}"


def generate_edit_interface(editable_sections: List[Dict]) -> str:
    """Generate edit interface HTML"""
    interface_html = """
<div class="plan-editor-container">
    <div class="editor-header">
        <h3>📝 Section Editor</h3>
        <p>Click any section to edit, system will automatically save your changes</p>
    </div>

    <div class="sections-container">
"""

    for section in editable_sections:
        section_html = f"""
        <div class="editable-section" data-section-id="{section['id']}" data-section-type="{section['type']}">
            <div class="section-header">
                <span class="section-type">{get_section_type_emoji(section['type'])}</span>
                <span class="section-title">{section['title']}</span>
                <button class="edit-section-btn" onclick="editSection('{section['id']}')">
                    ✏️ Edit
                </button>
            </div>

            <div class="section-preview">
                <div class="preview-content">{section['preview']}</div>
                <div class="section-content" style="display: none;">{_html_escape(section['content'])}</div>
            </div>
        </div>
"""
        interface_html += section_html

    interface_html += """
    </div>

    <div class="editor-actions">
        <button class="apply-changes-btn" onclick="applyAllChanges()">
            ✅ Apply All Changes
        </button>
        <button class="reset-changes-btn" onclick="resetAllChanges()">
            🔄 Reset All Changes
        </button>
    </div>
</div>

<script>
function editSection(sectionId) {
    const section = document.querySelector(`[data-section-id="${sectionId}"]`);
    const content = section.querySelector('.section-content').textContent;
    const type = section.getAttribute('data-section-type');

    // 检测当前主题
    const isDark = document.documentElement.classList.contains('dark');

    // 创建Edit对话框
    const editDialog = document.createElement('div');
    editDialog.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.6);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 10000;
    `;

    editDialog.innerHTML = `
        <div style="
            background: ${isDark ? '#2d3748' : 'white'};
            color: ${isDark ? '#f7fafc' : '#2d3748'};
            padding: 2rem;
            border-radius: 1rem;
            max-width: 90%;
            max-height: 90%;
            overflow-y: auto;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
        ">
            <h3 style="margin-bottom: 1rem; color: ${isDark ? '#f7fafc' : '#2d3748'};">
                ✏️ Edit Section - ${type}
            </h3>
            <textarea
                id="section-editor-${sectionId}"
                style="
                    width: 100%;
                    height: 400px;
                    padding: 1rem;
                    border: 2px solid ${isDark ? '#4a5568' : '#e2e8f0'};
                    border-radius: 0.5rem;
                    font-family: 'Fira Code', monospace;
                    font-size: 0.9rem;
                    resize: vertical;
                    line-height: 1.6;
                    background: ${isDark ? '#1a202c' : 'white'};
                    color: ${isDark ? '#f7fafc' : '#2d3748'};
                "
                placeholder="在此Edit Section内容..."
            >${content}</textarea>
            <div style="margin-top: 1rem;">
                <label style="display: block; margin-bottom: 0.5rem;">Editing Instructions (Optional):</label>
                <input
                    type="text"
                    id="edit-comment-${sectionId}"
                    style="
                        width: 100%;
                        padding: 0.5rem;
                        border: 1px solid ${isDark ? '#4a5568' : '#e2e8f0'};
                        border-radius: 0.25rem;
                        background: ${isDark ? '#1a202c' : 'white'};
                        color: ${isDark ? '#f7fafc' : '#2d3748'};
                    "
                    placeholder="Briefly describe your changes..."
                />
            </div>
            <div style="margin-top: 1.5rem; display: flex; gap: 1rem; justify-content: flex-end;">
                <button
                    onclick="document.body.removeChild(this.closest('.edit-dialog-overlay'))"
                    style="
                        padding: 0.5rem 1rem;
                        border: 1px solid ${isDark ? '#4a5568' : '#cbd5e0'};
                        background: ${isDark ? '#2d3748' : 'white'};
                        color: ${isDark ? '#f7fafc' : '#4a5568'};
                        border-radius: 0.5rem;
                        cursor: pointer;
                    "
                >Cancel</button>
                <button
                    onclick="saveSectionEdit('${sectionId}')"
                    style="
                        padding: 0.5rem 1rem;
                        background: linear-gradient(45deg, #667eea, #764ba2);
                        color: white;
                        border: none;
                        border-radius: 0.5rem;
                        cursor: pointer;
                    "
                >Save</button>
            </div>
        </div>
    `;

    editDialog.className = 'edit-dialog-overlay';
    document.body.appendChild(editDialog);

    // Close with ESC key
    const escapeHandler = (e) => {
        if (e.key === 'Escape') {
            document.body.removeChild(editDialog);
            document.removeEventListener('keydown', escapeHandler);
        }
    };
    document.addEventListener('keydown', escapeHandler);

    // Click outside to close
    editDialog.addEventListener('click', (e) => {
        if (e.target === editDialog) {
            document.body.removeChild(editDialog);
            document.removeEventListener('keydown', escapeHandler);
        }
    });
}

function saveSectionEdit(sectionId) {
    const newContent = document.getElementById(`section-editor-${sectionId}`).value;
    const comment = document.getElementById(`edit-comment-${sectionId}`).value;

    // 更新隐藏组件的值来触发Gradio事件
    const sectionIdInput = document.querySelector('#section_id_input textarea');
    const sectionContentInput = document.querySelector('#section_content_input textarea');
    const sectionCommentInput = document.querySelector('#section_comment_input textarea');
    const updateTrigger = document.querySelector('#section_update_trigger textarea');

    if (sectionIdInput && sectionContentInput && sectionCommentInput && updateTrigger) {
        sectionIdInput.value = sectionId;
        sectionContentInput.value = newContent;
        sectionCommentInput.value = comment;
        updateTrigger.value = Date.now().toString(); // 触发更新

        // 手动触发change事件
        sectionIdInput.dispatchEvent(new Event('input'));
        sectionContentInput.dispatchEvent(new Event('input'));
        sectionCommentInput.dispatchEvent(new Event('input'));
        updateTrigger.dispatchEvent(new Event('input'));
    }

    // 关闭对话框
    document.body.removeChild(document.querySelector('.edit-dialog-overlay'));

    // 更新Preview
    const section = document.querySelector(`[data-section-id="${sectionId}"]`);
    const preview = section.querySelector('.preview-content');
    preview.textContent = newContent.substring(0, 100) + '...';

    // 显示SaveSuccess Message
    showNotification('✅ 段落AlreadySave', 'success');
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#48bb78' : '#4299e1'};
        color: white;
        border-radius: 0.5rem;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        z-index: 10001;
        animation: slideIn 0.3s ease-out;
    `;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease-in forwards';
        setTimeout(() => document.body.removeChild(notification), 300);
    }, 3000);
}

// 添加必要的CSS动画
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(100%); opacity: 0; }
    }
`;
document.head.appendChild(style);
</script>
"""

    return interface_html


def _html_escape(text: str) -> str:
    """HTML escape函数"""
    return html.escape(text)


def get_section_type_emoji(section_type: str) -> str:
    """获取段落类型对应的emoji"""
    type_emojis = {
        'heading': '📋',
        'paragraph': '📝',
        'list': '📄',
        'code': '💻',
        'table': '📊'
    }
    return type_emojis.get(section_type, '📝')


def update_section_content(section_id: str, new_content: str, comment: str, plan_editor, format_response_func) -> str:
    """更新段落内容"""
    try:
        success = plan_editor.update_section(section_id, new_content, comment)

        if success:
            # 获取更新后的完整内容
            updated_content = plan_editor.get_modified_content()

            # Format化并返回
            formatted_content = format_response_func(updated_content) if format_response_func else updated_content

            logger.info(f"段落 {section_id} 更新Success")
            return formatted_content
        else:
            logger.error(f"段落 {section_id} 更新Failed")
            return "❌ 更新Failed"

    except Exception as e:
        logger.error(f"更新段落内容Failed: {str(e)}")
        return f"❌ 更新Failed: {str(e)}"


def get_edit_history(plan_editor) -> str:
    """Get edit history"""
    try:
        history = plan_editor.get_edit_history()

        if not history:
            return "暂NoneEdit History"

        history_html = """
<div class="edit-history">
    <h3>📜 Edit History</h3>
    <div class="history-list">
"""

        for i, edit in enumerate(reversed(history[-10:]), 1):  # 显示最近10次Edit
            timestamp = datetime.fromisoformat(edit['timestamp']).strftime('%Y-%m-%d %H:%M:%S')
            history_html += f"""
            <div class="history-item">
                <div class="history-header">
                    <span class="history-index">#{i}</span>
                    <span class="history-time">{timestamp}</span>
                    <span class="history-section">段落: {edit['section_id']}</span>
                </div>
                <div class="history-comment">{edit['user_comment'] or 'None说明'}</div>
            </div>
"""

        history_html += """
    </div>
</div>
"""

        return history_html

    except Exception as e:
        logger.error(f"获取Edit HistoryFailed: {str(e)}")
        return f"❌ 获取Edit HistoryFailed: {str(e)}"


def reset_plan_edits(plan_editor) -> str:
    """Reset所有Edit"""
    try:
        plan_editor.reset_to_original()
        logger.info("AlreadyReset所有Edit")
        return "✅ AlreadyReset到原始Version"
    except Exception as e:
        logger.error(f"ResetFailed: {str(e)}")
        return f"❌ ResetFailed: {str(e)}"


def fix_links_for_new_window(content: str) -> str:
    """修复所有链接为新窗口打开，解决魔塔平台链接问题"""
    # 匹配所有markdown链接Format [text](url)
    def replace_markdown_link(match):
        text = match.group(1)
        url = match.group(2)
        return f'<a href="{url}" target="_blank" rel="noopener noreferrer">{text}</a>'

    # 替换markdown链接
    content = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', replace_markdown_link, content)

    # 匹配所有HTML链接并添加target="_blank"
    def add_target_blank(match):
        full_tag = match.group(0)
        if 'target=' not in full_tag:
            # 在>前添加target="_blank"
            return full_tag.replace('>', ' target="_blank" rel="noopener noreferrer">')
        return full_tag

    # 替换HTML链接
    content = re.sub(r'<a [^>]*href=[^>]*>', add_target_blank, content)

    return content


def format_response(content: str) -> str:
    """Format化AI回复，美化显示并保持原始AIGenerate的Prompt"""

    # 修复所有链接为新窗口打开
    content = fix_links_for_new_window(content)

    # 添加时间戳和Format化标题
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 分割Development Plan和AI Coding Prompts
    parts = content.split('# AI Programming Assistant Prompts')

    if len(parts) >= 2:
        # 有明确的AI Coding Prompts部分
        plan_content = parts[0].strip()
        prompts_content = '# AI Programming Assistant Prompts' + parts[1]

        # 美化AI Coding Prompts部分
        enhanced_prompts = enhance_prompts_display(prompts_content)

        formatted_content = f"""
<div class="plan-header">

# 🚀 AI-Generated Development Plan

<div class="meta-info">

**⏰ Generation Time：** {timestamp}
**🤖 AI Model：** Qwen2.5-72B-Instruct
**💡 基于用户创意Intelligent AnalysisGenerate**
**🔗 AgentApplyMCP Service Enhancement**

</div>

</div>

---

{enhance_markdown_structure(plan_content)}

---

{enhanced_prompts}
"""
    else:
        # 没有明确分割，使用原始内容
        formatted_content = f"""
<div class="plan-header">

# 🚀 AI-Generated Development Plan

<div class="meta-info">

**⏰ Generation Time：** {timestamp}
**🤖 AI Model：** Qwen2.5-72B-Instruct
**💡 基于用户创意Intelligent AnalysisGenerate**
**🔗 AgentApplyMCP Service Enhancement**

</div>

</div>

---

{enhance_markdown_structure(content)}
"""

    return formatted_content


def enhance_prompts_display(prompts_content: str) -> str:
    """简化AI Coding Prompts显示"""
    lines = prompts_content.split('\n')
    enhanced_lines = []
    in_code_block = False

    for line in lines:
        stripped = line.strip()

        # 处理标题
        if stripped.startswith('# AI Programming Assistant Prompts'):
            enhanced_lines.append('')
            enhanced_lines.append('<div class="prompts-highlight">')
            enhanced_lines.append('')
            enhanced_lines.append('# 🤖 AI Programming Assistant Prompts')
            enhanced_lines.append('')
            enhanced_lines.append('> 💡 **User Guide**：以下Prompt基于您的项目需求定制Generate，可直接复制到 GitHub Copilot、ChatGPT、Claude 等AI编程工具中使用')
            enhanced_lines.append('')
            continue

        # 处理二级标题（Feature Module）
        if stripped.startswith('## ') and not in_code_block:
            title = stripped[3:].strip()
            enhanced_lines.append('')
            enhanced_lines.append(f'### 🎯 {title}')
            enhanced_lines.append('')
            continue

        # 处理代码块Start
        if stripped.startswith('```') and not in_code_block:
            in_code_block = True
            enhanced_lines.append('')
            enhanced_lines.append('```')
            continue

        # 处理代码块End
        if stripped.startswith('```') and in_code_block:
            in_code_block = False
            enhanced_lines.append('```')
            enhanced_lines.append('')
            continue

        # 其他内容直接添加
        enhanced_lines.append(line)

    # End高亮区域
    enhanced_lines.append('')
    enhanced_lines.append('</div>')

    return '\n'.join(enhanced_lines)


def clean_prompts_for_copy(prompts_content: str) -> str:
    """清理Prompt内容，移除HTML标签，优化复制体验"""
    # 移除HTML标签
    clean_content = re.sub(r'<[^>]+>', '', prompts_content)

    # 清理多余的空行
    lines = clean_content.split('\n')
    cleaned_lines = []

    for line in lines:
        stripped = line.strip()
        if stripped:
            cleaned_lines.append(line)
        elif cleaned_lines and cleaned_lines[-1].strip():  # 避免连续空行
            cleaned_lines.append('')

    return '\n'.join(cleaned_lines)


def enhance_markdown_structure(content: str) -> str:
    """增强Markdown结构，添加视觉亮点和层级"""
    lines = content.split('\n')
    enhanced_lines = []

    for line in lines:
        stripped = line.strip()

        # 增强一级标题
        if stripped and not stripped.startswith('#') and len(stripped) < 50 and '：' not in stripped and '.' not in stripped[:5]:
            if any(keyword in stripped for keyword in ['Product Overview', 'Technical Solution', 'Development Plan', 'Deployment Plan', 'Promotion Strategy', 'AI', 'Programming assistant', 'Prompt']):
                enhanced_lines.append(f"\n## 🎯 {stripped}\n")
                continue

        # 增强二级标题
        if stripped and '.' in stripped[:5] and len(stripped) < 100:
            if stripped[0].isdigit():
                enhanced_lines.append(f"\n### 📋 {stripped}\n")
                continue

        # 增强功能列表
        if stripped.startswith('主要功能') or stripped.startswith('Target Users'):
            enhanced_lines.append(f"\n#### 🔹 {stripped}\n")
            continue

        # 增强技术栈部分
        if stripped in ['前端', '后端', 'AI 模型', '工具和库']:
            enhanced_lines.append(f"\n#### 🛠️ {stripped}\n")
            continue

        # 增强标题
        if '' in stripped and '：' in stripped:
            if 'Phase ' in stripped and '' in stripped:
                try:
                    # 更健壮的号提取逻辑
                    parts = stripped.split('Phase ')
                    if len(parts) > 1:
                        phase_part = parts[1].split('')[0].strip()
                        phase_name = stripped.split('：')[1].strip() if '：' in stripped else ''
                        enhanced_lines.append(f"\n#### 🚀 Phase {phase_part}：{phase_name}\n")
                    else:
                        enhanced_lines.append(f"\n#### 🚀 {stripped}\n")
                except:
                    enhanced_lines.append(f"\n#### 🚀 {stripped}\n")
            else:
                enhanced_lines.append(f"\n#### 🚀 {stripped}\n")
            continue

        # 增强任务列表
        if stripped.startswith('任务：'):
            enhanced_lines.append(f"\n**📝 {stripped}**\n")
            continue

        # 保持原有缩进的其他内容
        enhanced_lines.append(line)

    return '\n'.join(enhanced_lines)
