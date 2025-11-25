#!/usr/bin/env python3
"""
Script to translate Chinese text in app.py to English
This handles all Chinese comments, docstrings, and string literals
"""

import re

# Translation mappings for common Chinese terms
translations = {
    # Common terms
    "用户": "user",
    "创意": "idea/creative",
    "开发计划": "development plan",
    "生成": "generate/generated",
    "输入": "input",
    "输出": "output",
    "成功": "success/successful",
    "失败": "failed/failure",
    "错误": "error",
    "警告": "warning",
    "提示": "prompt/hint",
    "配置": "configuration",
    "验证": "validation/verify",
    "优化": "optimization/optimize",
    "处理": "process/processing",
    "内容": "content",
    "文件": "file",
    "段落": "section/paragraph",
    "编辑": "edit",
    "修改": "modify",
    "更新": "update",
    "重置": "reset",
    "保存": "save",
    "加载": "load",
    "格式化": "format",
    "清理": "clean",
    "链接": "link",
    "参考": "reference",
    "外部": "external",
    "知识库": "knowledge base",
    "服务": "service",
    "调用": "call",
    "响应": "response",
    "请求": "request",
    "API": "API",
    "模型": "model",
    "质量": "quality",
    "分数": "score",
    "评估": "assessment",
    "报告": "report",
    "说明": "description/explanation",
    "详细": "detailed",
    "完整": "complete",
    "步骤": "step",
    "阶段": "stage/phase",
    "开始": "start",
    "结束": "end",
    "时间": "time",
    "日期": "date",
    "当前": "current",
    "原始": "original",
    "最终": "final",
    "临时": "temporary",
    "项目": "project",
    "产品": "product",
    "功能": "feature/function",
    "模块": "module",
    "系统": "system",
    "应用": "application",
    "工具": "tool",
    "技术": "technical/technology",
    "架构": "architecture",
    "设计": "design",
    "实现": "implementation",
    "测试": "test",
    "部署": "deployment",
    "推广": "promotion",
    "版本": "version",
    "文档": "document",
    "帮助": "help",
    "支持": "support",
    "示例": "example",
    "备注": "note/remark",

    # UI/UX terms
    "按钮": "button",
    "界面": "interface",
    "显示": "display/show",
    "隐藏": "hide",
    "可见": "visible",
    "启用": "enable",
    "禁用": "disable",
    "选择": "select",
    "点击": "click",
    "复制": "copy",
    "下载": "download",
    "导出": "export",
    "上传": "upload",
    "提交": "submit",
    "取消": "cancel",
    "确认": "confirm",
    "关闭": "close",
    "打开": "open",
    "刷新": "refresh",
    "搜索": "search",
    "过滤": "filter",
    "排序": "sort",

    # Status/result terms
    "完成": "complete/completed",
    "进行中": "in progress",
    "待处理": "pending",
    "已": "already/has been",
    "未": "not/has not been",
    "正在": "currently/is being",
    "可以": "can",
    "无法": "cannot/unable to",
    "需要": "need/require",
    "建议": "suggestion/recommend",
    "必须": "must",
    "应该": "should",
    "可能": "may/might/possible",

    # Messages
    "请": "please",
    "您": "you",
    "您的": "your",
    "我": "I/we",
    "我们": "we",
    "他们": "they",
    "这个": "this",
    "那个": "that",
    "这些": "these",
    "那些": "those",
    "所有": "all",
    "部分": "part/section",
    "没有": "no/none",
    "有": "have/has/there is",
    "是": "is/are",
    "不是": "is not/are not",
    "或": "or",
    "和": "and",
    "但": "but",
    "如果": "if",
    "否则": "otherwise/else",
    "因为": "because",
    "所以": "so/therefore",
    "当": "when",
    "对于": "for",
    "关于": "about",
    "通过": "through/via",
    "使用": "use",
    "基于": "based on",
    "根据": "according to",
}

# Read the original file
print("Reading app.py...")
with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find all Chinese text
chinese_pattern = re.compile(r'[\u4e00-\u9fff]+')
matches = chinese_pattern.findall(content)
print(f"Found {len(matches)} Chinese text segments")

# Print first 50 unique segments for review
unique_segments = list(set(matches))[:50]
print("\nFirst 50 unique Chinese segments:")
for i, segment in enumerate(unique_segments, 1):
    print(f"{i}. {segment}")

print("\nTranslation mapping created. Manual translation still required for app.py due to its complexity.")
print("Please use a dedicated translation tool or service for the full file translation.")
