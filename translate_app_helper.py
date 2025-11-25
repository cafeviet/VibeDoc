#!/usr/bin/env python3
"""
Helper script to translate app.py from Chinese to English
"""

# Translation mappings for common Chinese phrases in app.py
translations = {
    # Comments
    "# 导入模块化组件": "# Import modular components",
    "# 已移除 mcp_direct_client，使用 enhanced_mcp_client": "# Removed mcp_direct_client, using enhanced_mcp_client",
    "# 配置日志": "# Configure logging",
    "# API配置": "# API configuration",
    "# 应用启动时的初始化": "# Initialization at application startup",
    "# 验证配置": "# Validate configuration",

    # Log messages
    "🚀 VibeDoc：您的随身AI产品经理与架构师": "🚀 VibeDoc: Your AI Product Manager & Architect",

    # Docstrings
    "\"\"\"获取处理过程的详细说明\"\"\"": "\"\"\"Get detailed explanation of processing steps\"\"\"",
    "\"\"\"显示处理过程说明\"\"\"": "\"\"\"Show processing explanation\"\"\"",
    "\"\"\"隐藏处理过程说明\"\"\"": "\"\"\"Hide processing explanation\"\"\"",
    "\"\"\"优化用户输入的创意描述\"\"\"": "\"\"\"Optimize user's idea description\"\"\"",
    "\"\"\"验证用户输入\"\"\"": "\"\"\"Validate user input\"\"\"",
    "\"\"\"验证URL格式\"\"\"": "\"\"\"Validate URL format\"\"\"",
    "\"\"\"通过MCP服务获取URL的知识内容\"\"\"": "\"\"\"Fetch knowledge content from URL via MCP service\"\"\"",
    "\"\"\"获取MCP服务状态显示\"\"\"": "\"\"\"Get MCP service status display\"\"\"",
    "\"\"\"调用MCP服务\"\"\"": "\"\"\"Call MCP service\"\"\"",
    "\"\"\"获取外部知识\"\"\"": "\"\"\"Fetch external knowledge\"\"\"",
    "\"\"\"生成增强的参考信息\"\"\"": "\"\"\"Generate enhanced reference information\"\"\"",
    "\"\"\"验证并修复内容\"\"\"": "\"\"\"Validate and fix content\"\"\"",
    "\"\"\"计算内容质量得分\"\"\"": "\"\"\"Calculate content quality score\"\"\"",
    "\"\"\"修复Mermaid语法错误\"\"\"": "\"\"\"Fix Mermaid syntax errors\"\"\"",
    "\"\"\"增强Mermaid代码块\"\"\"": "\"\"\"Enhance Mermaid code blocks\"\"\"",
    "\"\"\"验证并清理链接\"\"\"": "\"\"\"Validate and clean links\"\"\"",
    "\"\"\"增强真实链接\"\"\"": "\"\"\"Enhance real links\"\"\"",
    "\"\"\"修复日期一致性\"\"\"": "\"\"\"Fix date consistency\"\"\"",
    "\"\"\"修复格式问题\"\"\"": "\"\"\"Fix formatting issues\"\"\"",
    "\"\"\"生成开发计划\"\"\"": "\"\"\"Generate development plan\"\"\"",
    "\"\"\"提取提示词部分\"\"\"": "\"\"\"Extract prompts section\"\"\"",
    "\"\"\"创建临时Markdown文件\"\"\"": "\"\"\"Create temporary Markdown file\"\"\"",
    "\"\"\"启用方案编辑\"\"\"": "\"\"\"Enable plan editing\"\"\"",
    "\"\"\"生成编辑界面\"\"\"": "\"\"\"Generate edit interface\"\"\"",
    "\"\"\"HTML转义\"\"\"": "\"\"\"HTML escape\"\"\"",
    "\"\"\"获取章节类型表情\"\"\"": "\"\"\"Get section type emoji\"\"\"",
    "\"\"\"更新章节内容\"\"\"": "\"\"\"Update section content\"\"\"",
    "\"\"\"获取编辑历史\"\"\"": "\"\"\"Get edit history\"\"\"",
    "\"\"\"重置方案编辑\"\"\"": "\"\"\"Reset plan edits\"\"\"",
    "\"\"\"修复链接为新窗口打开\"\"\"": "\"\"\"Fix links to open in new window\"\"\"",
    "\"\"\"格式化响应\"\"\"": "\"\"\"Format response\"\"\"",
    "\"\"\"增强提示词显示\"\"\"": "\"\"\"Enhance prompts display\"\"\"",
    "\"\"\"清理提示词用于复制\"\"\"": "\"\"\"Clean prompts for copying\"\"\"",
    "\"\"\"增强Markdown结构\"\"\"": "\"\"\"Enhance Markdown structure\"\"\"",

    # User-facing strings
    "❌ 请先输入您的产品创意！": "❌ Please enter your product idea first!",
    "❌ 请输入您的产品创意！": "❌ Please enter your product idea!",
    "创意优化成功！": "Idea Optimization Successful!",
    "优化建议：": "Optimization Suggestions:",
    "提示：": "Tip:",
    "优化后的描述更加详细和专业，将帮助生成更高质量的开发计划。您可以：": "The optimized description is more detailed and professional, which will help generate higher quality development plans. You can:",
    "直接使用优化后的描述生成计划": "Use the optimized description directly to generate plan",
    "根据需要手动调整优化结果": "Manually adjust optimization results as needed",
    "点击"重新优化"获得不同的优化建议": "Click 'Re-optimize' to get different optimization suggestions",
    "⚠️ 优化失败：": "⚠️ Optimization failed:",
    "❌ URL格式无效": "❌ Invalid URL format",
    "✅ URL格式有效": "✅ Valid URL format",

    # MCP related
    "🔍 正在通过MCP服务获取外部知识...": "🔍 Fetching external knowledge via MCP service...",
    "✅ 成功获取外部知识": "✅ Successfully fetched external knowledge",
    "⚠️ MCP服务调用失败": "⚠️ MCP service call failed",
    "❌ MCP服务不可用": "❌ MCP service unavailable",
    "🌐 MCP服务状态": "🌐 MCP Service Status",
    "已启用": "Enabled",
    "未启用": "Disabled",
    "服务名称": "Service Name",
    "状态": "Status",
    "服务URL": "Service URL",

    # Generation related
    "🚀 开始生成开发计划...": "🚀 Starting to generate development plan...",
    "✅ 方案生成成功！": "✅ Plan generated successfully!",
    "❌ 生成失败": "❌ Generation failed",
    "⚠️ 内容质量偏低": "⚠️ Content quality is low",
    "建议重新生成": "Suggest regenerating",
    "质量得分": "Quality score",

    # Export related
    "📄 导出": "📄 Export",
    "格式": "Format",
    "导出成功": "Export successful",
    "导出失败": "Export failed",

    # Errors
    "错误": "Error",
    "警告": "Warning",
    "失败": "Failed",
    "成功": "Success",

    # UI Elements
    "产品创意": "Product Idea",
    "参考链接": "Reference Link",
    "生成": "Generate",
    "优化创意": "Optimize Idea",
    "导出": "Export",
    "编辑": "Edit",
    "保存": "Save",
    "取消": "Cancel",
    "确认": "Confirm",
    "帮助": "Help",
    "关于": "About",
}

if __name__ == "__main__":
    import sys

    # Read app.py
    with open("app.py", "r", encoding="utf-8") as f:
        content = f.content()

    # Apply translations
    for chinese, english in translations.items():
        content = content.replace(chinese, english)

    # Write to new file
    with open("app_english.py", "w", encoding="utf-8") as f:
        f.write(content)

    print("Translation complete! Check app_english.py")
