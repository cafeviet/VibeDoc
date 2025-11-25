#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automatic Translation Script: Chinese to English for VibeDoc Project
This script translates all Chinese text in app.py to English
"""

import re

# Comprehensive translation dictionary
TRANSLATIONS = {
    # === COMMENTS ===
    "# 导入模块化组件": "# Import modular components",
    "# 已移除 mcp_direct_client，使用 enhanced_mcp_client": "# Removed mcp_direct_client, using enhanced_mcp_client",
    "# 配置日志": "# Configure logging",
    "# API配置": "# API configuration",
    "# 应用启动时的初始化": "# Initialization at application startup",
    "# 验证配置": "# Validate configuration",
    "# 调用提示词优化器": "# Call prompt optimizer",
    "# 构建优化提示词": "# Build optimization prompt",
    "# 调用AI优化": "# Call AI optimization",
    "# 解析优化结果": "# Parse optimization result",

    # === LOG MESSAGES ===
    "🚀 VibeDoc：您的随身AI产品经理与架构师": "🚀 VibeDoc: Your AI Product Manager & Architect",
    "🔍 正在通过MCP服务获取外部知识...": "🔍 Fetching external knowledge via MCP service...",
    "✅ 成功获取外部知识": "✅ Successfully fetched external knowledge",
    "⚠️ MCP服务调用失败": "⚠️ MCP service call failed",
    "❌ MCP服务不可用": "❌ MCP service unavailable",
    "🚀 开始生成开发计划...": "🚀 Starting to generate development plan...",
    "✅ 方案生成成功！": "✅ Plan generated successfully!",
    "❌ 生成失败": "❌ Generation failed",
    "⚠️ 内容质量偏低，建议重新生成": "⚠️ Content quality is low, suggest regenerating",

    # === DOCSTRINGS ===
    '"""获取处理过程的详细说明"""': '"""Get detailed explanation of processing steps"""',
    '"""显示处理过程说明"""': '"""Show processing explanation"""',
    '"""隐藏处理过程说明"""': '"""Hide processing explanation"""',
    '"""优化用户输入的创意描述"""': '"""Optimize user input idea description"""',
    '"""验证用户输入"""': '"""Validate user input"""',
    '"""验证URL格式"""': '"""Validate URL format"""',
    '"""通过MCP服务获取URL的知识内容"""': '"""Fetch knowledge content from URL via MCP service"""',
    '"""获取MCP服务状态显示"""': '"""Get MCP service status display"""',
    '"""调用MCP服务"""': '"""Call MCP service"""',
    '"""获取外部知识"""': '"""Fetch external knowledge"""',
    '"""生成增强的参考信息"""': '"""Generate enhanced reference information"""',
    '"""验证并修复内容"""': '"""Validate and fix content"""',
    '"""计算内容质量得分"""': '"""Calculate content quality score"""',
    '"""修复Mermaid语法错误"""': '"""Fix Mermaid syntax errors"""',
    '"""增强Mermaid代码块"""': '"""Enhance Mermaid code blocks"""',
    '"""验证并清理链接"""': '"""Validate and clean links"""',
    '"""增强真实链接"""': '"""Enhance real links"""',
    '"""修复日期一致性"""': '"""Fix date consistency"""',
    '"""修复格式问题"""': '"""Fix formatting issues"""',
    '"""生成开发计划"""': '"""Generate development plan"""',
    '"""提取提示词部分"""': '"""Extract prompts section"""',
    '"""创建临时Markdown文件"""': '"""Create temporary Markdown file"""',
    '"""启用方案编辑"""': '"""Enable plan editing"""',
    '"""生成编辑界面"""': '"""Generate edit interface"""',
    '"""HTML转义"""': '"""HTML escape"""',
    '"""获取章节类型表情"""': '"""Get section type emoji"""',
    '"""更新章节内容"""': '"""Update section content"""',
    '"""获取编辑历史"""': '"""Get edit history"""',
    '"""重置方案编辑"""': '"""Reset plan edits"""',
    '"""修复链接为新窗口打开"""': '"""Fix links to open in new window"""',
    '"""格式化响应"""': '"""Format response"""',
    '"""增强提示词显示"""': '"""Enhance prompts display"""',
    '"""清理提示词用于复制"""': '"""Clean prompts for copying"""',
    '"""增强Markdown结构"""': '"""Enhance Markdown structure"""',

    # === USER-FACING MESSAGES ===
    "❌ 请先输入您的产品创意！": "❌ Please enter your product idea first!",
    "❌ 请输入您的产品创意！": "❌ Please enter your product idea!",
    "创意优化成功！": "Idea Optimization Successful!",
    "优化建议：": "Optimization Suggestions:",
    "提示：": "Tip:",
    "优化后的描述更加详细和专业，将帮助生成更高质量的开发计划。您可以：": "The optimized description is more detailed and professional, helping generate higher quality development plans. You can:",
    "直接使用优化后的描述生成计划": "Use the optimized description directly to generate plan",
    "根据需要手动调整优化结果": "Manually adjust optimization results as needed",
    '点击"重新优化"获得不同的优化建议': 'Click "Re-optimize" to get different optimization suggestions',
    "⚠️ 优化失败：": "⚠️ Optimization failed: ",
    "❌ URL格式无效": "❌ Invalid URL format",
    "✅ URL格式有效": "✅ Valid URL format",

    # === MCP SERVICE RELATED ===
    "🌐 MCP服务状态": "🌐 MCP Service Status",
    "已启用": "Enabled",
    "未启用": "Disabled",
    "不可用": "Unavailable",
    "服务名称": "Service Name",
    "状态": "Status",
    "服务URL": "Service URL",
    "当前MCP服务配置：": "Current MCP Service Configuration:",
    "没有可用的MCP服务": "No available MCP services",

    # === QUALITY & VALIDATION ===
    "质量得分": "Quality Score",
    "内容长度": "Content Length",
    "标题数量": "Number of Headings",
    "代码块数量": "Number of Code Blocks",
    "列表项数量": "Number of List Items",
    "技术术语数量": "Number of Technical Terms",

    # === EXPORT RELATED ===
    "📄 导出": "📄 Export",
    "格式": "Format",
    "导出成功": "Export Successful",
    "导出失败": "Export Failed",
    "下载": "Download",

    # === UI ELEMENTS ===
    "产品创意": "Product Idea",
    "参考链接": "Reference Link",
    "生成开发计划": "Generate Development Plan",
    "生成": "Generate",
    "优化创意": "Optimize Idea",
    "重新优化": "Re-optimize",
    "导出": "Export",
    "编辑": "Edit",
    "保存": "Save",
    "取消": "Cancel",
    "确认": "Confirm",
    "帮助": "Help",
    "关于": "About",
    "查看处理过程": "View Processing Details",
    "隐藏处理过程": "Hide Processing Details",

    # === TAB NAMES ===
    "生成开发计划": "Generate Development Plan",
    "AI编程提示词": "AI Coding Prompts",
    "计划编辑器": "Plan Editor",
    "帮助说明": "Help & Instructions",

    # === PROMPTS & SYSTEM MESSAGES (AI Generation) ===
    "你是一位资深的产品架构师": "You are a senior product architect",
    "你是一个专业的产品经理和技术顾问": "You are a professional product manager and technical consultant",
    "请帮助优化这个创意描述": "Please help optimize this idea description",
    "核心功能": "Core Functions",
    "目标用户": "Target Users",
    "使用场景": "Usage Scenarios",
    "技术特点": "Technical Features",
    "商业价值": "Business Value",

    # === SECTION HEADERS ===
    "## 产品概述": "## Product Overview",
    "## 技术方案": "## Technical Solution",
    "## 开发计划": "## Development Plan",
    "## 部署方案": "## Deployment Strategy",
    "## 增长策略": "## Growth Strategy",
    "## AI编程提示词": "## AI Coding Prompts",
    "### 背景": "### Background",
    "### 目标用户": "### Target Users",
    "### 核心功能": "### Core Functions",
    "### 技术选型": "### Technology Selection",
    "### 系统架构": "### System Architecture",
    "### 数据库设计": "### Database Design",
    "### 开发阶段": "### Development Phases",
    "### 时间规划": "### Timeline",
    "### 部署环境": "### Deployment Environment",
    "### 运维监控": "### Operations & Monitoring",

    # === ERROR MESSAGES ===
    "错误": "Error",
    "警告": "Warning",
    "失败": "Failed",
    "成功": "Success",
    "异常": "Exception",
    "超时": "Timeout",
    "连接失败": "Connection Failed",
    "解析错误": "Parse Error",
    "无效的": "Invalid",
    "不支持": "Unsupported",

    # === COMMON WORDS ===
    "是": "Yes",
    "否": "No",
    "启用": "Enable",
    "禁用": "Disable",
    "开始": "Start",
    "结束": "End",
    "正在": "Processing",
    "完成": "Completed",
    "进行中": "In Progress",
    "等待": "Waiting",
    "已": "Already",
    "未": "Not",

    # === ADDITIONAL SPECIFIC TRANSLATIONS ===
    "输入您的产品创意": "Enter your product idea",
    "可选：添加参考链接": "Optional: Add reference link",
    "点击生成按钮开始": "Click Generate button to start",
    "预计耗时": "Estimated time",
    "秒": "seconds",
    "分钟": "minutes",
    "请稍候": "Please wait",
    "处理中": "Processing",
    "生成中": "Generating",

    # === PROMPT RELATED ===
    "提示词": "Prompt",
    "功能模块": "Feature Module",
    "技术要求": "Technical Requirements",
    "实现思路": "Implementation Approach",
    "注意事项": "Notes",
    "期望输出": "Expected Output",

    # === EDIT RELATED ===
    "编辑历史": "Edit History",
    "修改时间": "Modified Time",
    "修改内容": "Modified Content",
    "修改说明": "Modification Notes",
    "恢复": "Restore",
    "应用": "Apply",

    # === HELP TEXT ===
    "使用说明": "User Guide",
    "快速开始": "Quick Start",
    "常见问题": "FAQ",
    "联系我们": "Contact Us",
    "版本信息": "Version Info",
}

def translate_file(input_file, output_file):
    """
    Translate Chinese text in file to English
    """
    print(f"Reading {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    print("Translating...")
    original_content = content

    # Apply translations (sorted by length, longest first to avoid partial replacements)
    for chinese, english in sorted(TRANSLATIONS.items(), key=lambda x: len(x[0]), reverse=True):
        if chinese in content:
            count = content.count(chinese)
            content = content.replace(chinese, english)
            print(f"  ✓ Translated '{chinese[:50]}...' ({count} occurrences)")

    # Save translated version
    print(f"\nWriting to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(content)

    # Count remaining Chinese characters
    chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
    remaining_chinese = chinese_pattern.findall(content)

    if remaining_chinese:
        print(f"\n⚠️  Warning: {len(remaining_chinese)} Chinese text segments still remaining:")
        for i, text in enumerate(remaining_chinese[:20]):  # Show first 20
            print(f"  {i+1}. {text}")
        if len(remaining_chinese) > 20:
            print(f"  ... and {len(remaining_chinese) - 20} more")
    else:
        print("\n✅ All Chinese text has been translated!")

    # Statistics
    changes_made = content != original_content
    if changes_made:
        print(f"\n📊 Translation Statistics:")
        print(f"  - Total translations applied: {len([k for k in TRANSLATIONS if k in original_content])}")
        print(f"  - File size: {len(content)} characters")
        print(f"  - Changes made: Yes")
    else:
        print("\n⚠️  No changes were made to the file")

    return changes_made

if __name__ == "__main__":
    import sys
    import io

    # Fix Windows console encoding
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("=" * 60)
    print("VibeDoc Translation Script: Chinese to English")
    print("=" * 60)
    print()

    # Translate app.py
    success = translate_file(
        "app.py",
        "app.py"  # Overwrite the same file
    )

    if success:
        print("\n" + "=" * 60)
        print("✅ Translation completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Review the translated app.py")
        print("2. Test the application: python app.py")
        print("3. Check for any remaining Chinese text")
        print("4. Verify all functionality works correctly")
    else:
        print("\n" + "=" * 60)
        print("⚠️  Translation completed with warnings")
        print("=" * 60)

    sys.exit(0 if success else 1)
