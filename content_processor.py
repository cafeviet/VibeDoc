"""
Content Processing Module

This module handles content validation, quality scoring, and various content fixing operations
including Mermaid syntax fixes, link validation, date consistency, and formatting improvements.

Functions:
    - validate_and_fix_content(): Main content validation and fixing function
    - calculate_quality_score(): Calculate content quality score (0-100)
    - fix_mermaid_syntax(): Fix syntax errors in Mermaid diagrams
    - enhance_mermaid_blocks(): Enhance Mermaid code blocks
    - validate_and_clean_links(): Validate and clean fake links
    - enhance_real_links(): Validate and enhance real links
    - fix_date_consistency(): Fix date consistency issues
    - fix_formatting_issues(): Fix formatting issues
"""

import re
import logging
from datetime import datetime
from urllib.parse import urlparse
from typing import Optional

# Configure logging
logger = logging.getLogger(__name__)


def validate_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def validate_and_fix_content(content: str) -> str:
    """Validate and fix generated content, including Mermaid syntax, link validation, etc."""
    if not content:
        return content

    logger.info("🔍 StartContent validation和修复...")

    # Record fix items
    fixes_applied = []

    # Calculate initial quality score
    initial_quality_score = calculate_quality_score(content)
    logger.info(f"📊 Initial content quality score: {initial_quality_score}/100")

    # 1. Fix Mermaid diagram syntax errors
    original_content = content
    content = fix_mermaid_syntax(content)
    if content != original_content:
        fixes_applied.append("Fixed Mermaid diagram syntax")

    # 2. Validate and clean fake links
    original_content = content
    content = validate_and_clean_links(content)
    if content != original_content:
        fixes_applied.append("Cleaned fake links")

    # 3. Fix date consistency
    original_content = content
    content = fix_date_consistency(content)
    if content != original_content:
        fixes_applied.append("Updated outdated dates")

    # 4. Fix formatting issues
    original_content = content
    content = fix_formatting_issues(content)
    if content != original_content:
        fixes_applied.append("Fixed formatting issues")

    # Recalculate quality score
    final_quality_score = calculate_quality_score(content)

    # Remove quality report display, only log
    if final_quality_score > initial_quality_score + 5:
        improvement = final_quality_score - initial_quality_score
        logger.info(f"📈 Content quality improved: {initial_quality_score}/100 → {final_quality_score}/100 (improvement{improvement}分)")
        if fixes_applied:
            logger.info(f"🔧 Applied fixes: {', '.join(fixes_applied)}")

    logger.info(f"✅ Content validation and fixing completed, final quality score: {final_quality_score}/100")
    if fixes_applied:
        logger.info(f"🔧 Applied the following fixes: {', '.join(fixes_applied)}")

    return content


def calculate_quality_score(content: str) -> int:
    """Calculate content quality score (0-100)"""
    if not content:
        return 0

    score = 0
    max_score = 100

    # 1. Basic content completeness (30 points)
    if len(content) > 500:
        score += 15
    if len(content) > 2000:
        score += 15

    # 2. Structure completeness (25 points)
    structure_checks = [
        '# 🚀 AI-Generated Development Plan',  # 标题
        '## 🤖 AI Programming Assistant Prompts',   # AIPrompt部分
        '```mermaid',              # Mermaid图表
        'Project Development Gantt Chart',           # 甘特图
    ]

    for check in structure_checks:
        if check in content:
            score += 6

    # 3. Date accuracy (20 points)
    current_year = datetime.now().year

    # Check if there are current year or later dates
    recent_dates = re.findall(r'202[5-9]-\d{2}-\d{2}', content)
    if recent_dates:
        score += 10

    # Check if there are no expired dates
    old_dates = re.findall(r'202[0-3]-\d{2}-\d{2}', content)
    if not old_dates:
        score += 10

    # 4. Link quality (15 points)
    fake_link_patterns = [
        r'blog\.csdn\.net/username',
        r'github\.com/username',
        r'example\.com',
        r'xxx\.com'
    ]

    has_fake_links = any(re.search(pattern, content, re.IGNORECASE) for pattern in fake_link_patterns)
    if not has_fake_links:
        score += 15

    # 5. Mermaid syntax quality (10 points)
    mermaid_issues = [
        r'## 🎯 [A-Z]',  # Erroneous titles in diagrams
        r'```mermaid\n## 🎯',  # Format error
    ]

    has_mermaid_issues = any(re.search(pattern, content, re.MULTILINE) for pattern in mermaid_issues)
    if not has_mermaid_issues:
        score += 10

    return min(score, max_score)


def fix_mermaid_syntax(content: str) -> str:
    """Fix syntax errors in Mermaid diagrams and optimize rendering"""
    # Fix common Mermaid syntax errors
    fixes = [
        # Remove extra symbols and markers in diagram code
        (r'## 🎯 ([A-Z]\s*-->)', r'\1'),
        (r'## 🎯 (section [^)]+)', r'\1'),
        (r'(\n|\r\n)## 🎯 ([A-Z]\s*-->)', r'\n    \2'),
        (r'(\n|\r\n)## 🎯 (section [^\n]+)', r'\n    \2'),

        # Fix redundant symbols in node definitions
        (r'## 🎯 ([A-Z]\[[^\]]+\])', r'\1'),

        # Ensure Mermaid code block format is correct
        (r'```mermaid\n## 🎯', r'```mermaid'),

        # Remove title level errors
        (r'\n##+ 🎯 ([A-Z])', r'\n    \1'),

        # Fix Chinese node name issues - thoroughly clean quote format
        (r'([A-Z]+)\["([^"]+)"\]', r'\1["\2"]'),  # Standard format: A["text"]
        (r'([A-Z]+)\[""([^"]+)""\]', r'\1["\2"]'),  # Double quote error: A[""text""]
        (r'([A-Z]+)\["⚡"([^"]+)""\]', r'\1["\2"]'),  # With emoji error
        (r'([A-Z]+)\[([^\]]*[^\x00-\x7F][^\]]*)\]', r'\1["\2"]'),  # Chinese without quotes

        # Ensure flowchart syntax is correct
        (r'graph TB\n\s*graph', r'graph TB'),
        (r'flowchart TD\n\s*flowchart', r'flowchart TD'),

        # Fix arrow syntax
        (r'-->', r' --> '),
        (r'-->([A-Z])', r'--> \1'),
        (r'([A-Z])-->', r'\1 -->'),
    ]

    for pattern, replacement in fixes:
        content = re.sub(pattern, replacement, content, flags=re.MULTILINE)

    # Add Mermaid rendering enhancement markers
    content = enhance_mermaid_blocks(content)

    return content


def enhance_mermaid_blocks(content: str) -> str:
    """Simplify Mermaid code block processing to avoid rendering conflicts"""
    # Find all Mermaid code blocks and return directly without adding extra wrappers
    # Because wrappers may cause rendering issues
    mermaid_pattern = r'```mermaid\n(.*?)\n```'

    def clean_mermaid_block(match):
        mermaid_content = match.group(1)
        # Return cleaned Mermaid block directly
        return f'```mermaid\n{mermaid_content}\n```'

    content = re.sub(mermaid_pattern, clean_mermaid_block, content, flags=re.DOTALL)

    return content


def validate_and_clean_links(content: str) -> str:
    """验证和Cleaned fake links，增强链接质量"""
    # Detect and remove fake link patterns
    fake_link_patterns = [
        # Markdown link format
        r'\[([^\]]+)\]\(https?://blog\.csdn\.net/username/article/details/\d+\)',
        r'\[([^\]]+)\]\(https?://github\.com/username/[^\)]+\)',
        r'\[([^\]]+)\]\(https?://[^/]*example\.com[^\)]*\)',
        r'\[([^\]]+)\]\(https?://[^/]*xxx\.com[^\)]*\)',
        r'\[([^\]]+)\]\(https?://[^/]*test\.com[^\)]*\)',
        r'\[([^\]]+)\]\(https?://localhost[^\)]*\)',

        # New: More fake link patterns
        r'\[([^\]]+)\]\(https?://medium\.com/@[^/]+/[^\)]*\d{9,}[^\)]*\)',  # Medium fake article
        r'\[([^\]]+)\]\(https?://github\.com/[^/]+/[^/\)]*education[^\)]*\)',  # GitHub fake education project
        r'\[([^\]]+)\]\(https?://www\.kdnuggets\.com/\d{4}/\d{2}/[^\)]*\)',  # KDNuggets fake article
        r'\[([^\]]+)\]\(https0://[^\)]+\)',  # Erroneous protocol

        # Plain URL format
        r'https?://blog\.csdn\.net/username/article/details/\d+',
        r'https?://github\.com/username/[^\s\)]+',
        r'https?://[^/]*example\.com[^\s\)]*',
        r'https?://[^/]*xxx\.com[^\s\)]*',
        r'https?://[^/]*test\.com[^\s\)]*',
        r'https?://localhost[^\s\)]*',
        r'https0://[^\s\)]+',  # Erroneous protocol
        r'https?://medium\.com/@[^/]+/[^\s]*\d{9,}[^\s]*',
        r'https?://github\.com/[^/]+/[^/\s]*education[^\s]*',
        r'https?://www\.kdnuggets\.com/\d{4}/\d{2}/[^\s]*',
    ]

    for pattern in fake_link_patterns:
        # Replace fake links with plain text descriptions
        def replace_fake_link(match):
            if match.groups():
                return f"**{match.group(1)}** (Based on industry standards)"
            else:
                return "(Based on industry best practices)"

        content = re.sub(pattern, replace_fake_link, content, flags=re.IGNORECASE)

    # Validate and enhance real links
    content = enhance_real_links(content)

    return content


def enhance_real_links(content: str) -> str:
    """Validate and enhance availability of real links"""
    # Find all markdown links
    link_pattern = r'\[([^\]]+)\]\(([^)]+)\)'

    def validate_link(match):
        link_text = match.group(1)
        link_url = match.group(2)

        # Check if URL format is valid
        if not validate_url(link_url):
            return f"**{link_text}** (Reference resource)"

        # Check if it is a common technical documentation website
        trusted_domains = [
            'docs.python.org', 'nodejs.org', 'reactjs.org', 'vuejs.org',
            'angular.io', 'flask.palletsprojects.com', 'fastapi.tiangolo.com',
            'docker.com', 'kubernetes.io', 'github.com', 'gitlab.com',
            'stackoverflow.com', 'developer.mozilla.org', 'w3schools.com',
            'jwt.io', 'redis.io', 'mongodb.com', 'postgresql.org',
            'mysql.com', 'nginx.org', 'apache.org'
        ]

        # If it is a trusted domain, keep the link
        for domain in trusted_domains:
            if domain in link_url.lower():
                return f"[{link_text}]({link_url})"

        # For other links, convert to safe text reference
        return f"**{link_text}** (Technical reference)"

    content = re.sub(link_pattern, validate_link, content)

    return content


def fix_date_consistency(content: str) -> str:
    """Fix date consistency issues"""
    current_year = datetime.now().year

    # Replace dates before 2024 with current year
    old_year_patterns = [
        r'202[0-3]-\d{2}-\d{2}',  # Dates from 2020-2023
        r'202[0-3]year',            # Year 2020-2023
    ]

    for pattern in old_year_patterns:
        def replace_old_date(match):
            old_date = match.group(0)
            if '-' in old_date:
                # Date format: YYYY-MM-DD
                parts = old_date.split('-')
                return f"{current_year}-{parts[1]}-{parts[2]}"
            else:
                # Year format: YYYY year
                return f"{current_year}year"

        content = re.sub(pattern, replace_old_date, content)

    return content


def fix_formatting_issues(content: str) -> str:
    """Fix formatting issues"""
    # Fix common formatting issues
    fixes = [
        # Fix empty or erroneously formatted titles
        (r'#### 🚀 \*\*$', r'#### 🚀 **Development Phase**'),
        (r'#### 🚀 Phase：\*\*', r'#### 🚀 **Phase 1**：'),
        (r'### 📋 (\d+)\. \*\*Phase \d+', r'### 📋 \1. **Phase \1'),

        # Fix table formatting issues
        (r'\n## 🎯 \| ([^|]+) \| ([^|]+) \| ([^|]+) \|', r'\n| \1 | \2 | \3 |'),
        (r'\n### 📋 (\d+)\. \*\*([^*]+)\*\*：', r'\n**\1. \2**：'),
        (r'\n### 📋 (\d+)\. \*\*([^*]+)\*\*$', r'\n**\1. \2**'),

        # Fix redundant blank lines
        (r'\n{4,}', r'\n\n\n'),

        # Fix incomplete paragraph endings
        (r'##\n\n---', r'## Summary\n\nThe above is a complete development plan and technical solution.\n\n---'),
    ]

    for pattern, replacement in fixes:
        content = re.sub(pattern, replacement, content, flags=re.MULTILINE)

    return content
