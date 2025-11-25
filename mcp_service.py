"""
MCP Service Integration
Handles external knowledge retrieval via MCP services
"""

import logging
import json
import requests
from datetime import datetime
from typing import Tuple, Dict, Any
from urllib.parse import urlparse

logger = logging.getLogger(__name__)


def fetch_knowledge_from_url_via_mcp(url: str) -> Tuple[bool, str]:
    """
    Fetch knowledge from URL via enhanced async MCP service

    Args:
        url: URL to fetch content from

    Returns:
        Tuple[bool, str]: (success, content)
    """
    from enhanced_mcp_client import call_fetch_mcp_async, call_deepwiki_mcp_async

    # Intelligently select MCP service
    if "deepwiki.org" in url.lower():
        # DeepWiki MCP specifically handles deepwiki.org domain
        try:
            logger.info(f"🔍 Detected deepwiki.org link, using async DeepWiki MCP: {url}")
            result = call_deepwiki_mcp_async(url)

            if result.success and result.data and len(result.data.strip()) > 10:
                logger.info(f"✅ DeepWiki MCP async call successful, content length: {len(result.data)}, time: {result.execution_time:.2f}s")
                return True, result.data
            else:
                logger.warning(f"⚠️ DeepWiki MCP failed, switching to Fetch MCP: {result.error_message}")
        except Exception as e:
            logger.error(f"❌ DeepWiki MCP call exception, switching to Fetch MCP: {str(e)}")

    # Use generic async Fetch MCP service
    try:
        logger.info(f"🌐 Using async Fetch MCP to retrieve content: {url}")
        result = call_fetch_mcp_async(url, max_length=8000)  # Increased length limit

        if result.success and result.data and len(result.data.strip()) > 10:
            logger.info(f"✅ Fetch MCP async call successful, content length: {len(result.data)}, time: {result.execution_time:.2f}s")
            return True, result.data
        else:
            logger.warning(f"⚠️ Fetch MCP call failed: {result.error_message}")
            return False, f"MCP service call failed: {result.error_message or 'Unknown error'}"
    except Exception as e:
        logger.error(f"❌ Fetch MCP call exception: {str(e)}")
        return False, f"MCP service call exception: {str(e)}"


def get_mcp_status_display() -> str:
    """
    Get MCP service status display

    Returns:
        str: Formatted status display
    """
    try:
        from enhanced_mcp_client import async_mcp_client

        # Quick test of two service connectivity
        # Test Fetch MCP
        fetch_test_result = async_mcp_client.call_mcp_service_async(
            "fetch", "fetch", {"url": "https://httpbin.org/get", "max_length": 100}
        )
        fetch_ok = fetch_test_result.success
        fetch_time = fetch_test_result.execution_time

        # Test DeepWiki MCP
        deepwiki_test_result = async_mcp_client.call_mcp_service_async(
            "deepwiki", "deepwiki_fetch", {"url": "https://deepwiki.org/openai/openai-python", "mode": "aggregate"}
        )
        deepwiki_ok = deepwiki_test_result.success
        deepwiki_time = deepwiki_test_result.execution_time

        # Build status display
        fetch_icon = "✅" if fetch_ok else "❌"
        deepwiki_icon = "✅" if deepwiki_ok else "❌"

        status_lines = [
            "## 🚀 Async MCP Service Status",
            f"- {fetch_icon} **Fetch MCP**: {'Online' if fetch_ok else 'Offline'} (General web scraping)"
        ]

        if fetch_ok:
            status_lines.append(f"  ⏱️ Response time: {fetch_time:.2f}s")

        status_lines.append(f"- {deepwiki_icon} **DeepWiki MCP**: {'Online' if deepwiki_ok else 'Offline'} (deepwiki.org only)")

        if deepwiki_ok:
            status_lines.append(f"  ⏱️ Response time: {deepwiki_time:.2f}s")

        status_lines.extend([
            "",
            "🧠 **Smart Async Routing:**",
            "- `deepwiki.org` → DeepWiki MCP (async processing)",
            "- Other sites → Fetch MCP (async processing)",
            "- HTTP 202 → SSE listening → Result retrieval",
            "- Automatic fallback + error recovery"
        ])

        return "\n".join(status_lines)

    except Exception as e:
        return f"## MCP Service Status\n- ❌ **Check failed**: {str(e)}\n- 💡 Please ensure enhanced_mcp_client.py file exists"


def fetch_external_knowledge(reference_url: str) -> str:
    """
    Fetch external knowledge base content
    Using modular MCP manager, preventing fake link generation

    Args:
        reference_url: Reference URL to fetch from

    Returns:
        str: Fetched knowledge or error message
    """
    if not reference_url or not reference_url.strip():
        return ""

    # Validate URL accessibility
    url = reference_url.strip()
    logger.info(f"🔍 Starting to process external reference link: {url}")

    try:
        # Simple HEAD request to check URL existence
        logger.info(f"🌐 Validating link accessibility: {url}")
        response = requests.head(url, timeout=10, allow_redirects=True)
        logger.info(f"📡 Link validation result: HTTP {response.status_code}")

        if response.status_code >= 400:
            logger.warning(f"⚠️ Provided URL is not accessible: {url} (HTTP {response.status_code})")
            return f"""
## ⚠️ Reference Link Status Notice

**🔗 Provided link**: {url}

**❌ Link status**: Cannot access (HTTP {response.status_code})

**💡 Suggestions**:
- Please check if the link is correct
- Or remove the reference link and use pure AI generation mode
- AI will generate professional development plan based on idea description

---
"""
        else:
            logger.info(f"✅ Link is accessible, status code: {response.status_code}")

    except requests.exceptions.Timeout:
        logger.warning(f"⏰ URL validation timeout: {url}")
        return f"""
## 🔗 Reference Link Processing Note

**📍 Provided link**: {url}

**⏰ Processing status**: Link validation timeout

**🤖 AI Processing**: Will perform intelligent analysis based on idea content, without relying on external links

**💡 Note**: To ensure generation quality, AI will generate complete plan based on idea description, avoiding uncertain external content references

---
"""
    except Exception as e:
        logger.warning(f"⚠️ URL validation failed: {url} - {str(e)}")
        return f"""
## 🔗 Reference Link Processing Note

**📍 Provided link**: {url}

**🔍 Processing status**: Temporarily unable to validate link availability ({str(e)[:100]})

**🤖 AI Processing**: Will perform intelligent analysis based on idea content, without relying on external links

**💡 Note**: To ensure generation quality, AI will generate complete plan based on idea description, avoiding uncertain external content references

---
"""

    # Attempt to call MCP service
    logger.info(f"🔄 Attempting to call MCP service to retrieve knowledge...")
    mcp_start_time = datetime.now()
    success, knowledge = fetch_knowledge_from_url_via_mcp(url)
    mcp_duration = (datetime.now() - mcp_start_time).total_seconds()

    logger.info(f"📊 MCP service call result: Success={success}, Content Length={len(knowledge) if knowledge else 0}, Duration={mcp_duration:.2f}s")

    if success and knowledge and len(knowledge.strip()) > 50:
        # MCP service successfully returned valid content
        logger.info(f"✅ MCP service successfully retrieved knowledge, Content Length: {len(knowledge)} characters")

        # Verify that returned content contains actual knowledge and not error information
        if not any(keyword in knowledge.lower() for keyword in ['error', 'failed', 'Error', 'Failed', 'Unavailable']):
            return f"""
## 📚 External Knowledge Base Reference

**🔗 Source Link**: {url}

**✅ Retrieval Status**: Successfully retrieved via MCP service

**📊 Content Overview**: Retrieved {len(knowledge)} characters of reference material

---

{knowledge}

---
"""
        else:
            logger.warning(f"⚠️ MCP returned content contains error information: {knowledge[:200]}")
    else:
        # MCP service failed or returned invalid content, provide clear explanation
        logger.warning(f"⚠️ MCP service call failed or returned invalid content")

        # Detailed diagnosis of MCP service status
        mcp_status = get_mcp_status_display()
        logger.info(f"🔍 MCP service status details: {mcp_status}")

        return f"""
## 🔗 External Knowledge Processing Note

**📍 Reference Link**: {url}

**🎯 Processing Mode**: Intelligent Analysis Mode

**🔧 MCP Service status**:
{mcp_status}

**💭 Processing Strategy**: External knowledge service is temporarily unavailable, AI will generate plan based on:
- ✅ In-depth analysis based on idea description
- ✅ Industry best practices
- ✅ Complete technical solution
- ✅ Practical programming prompts

**🎉 Advantages**: Ensures accuracy and reliability of generated content, avoids referencing uncertain external information

**🔧 Technical Details**:
- MCP call duration: {mcp_duration:.2f}s
- Returned content length: {len(knowledge) if knowledge else 0} characters
- Service status: {'Success' if success else 'Failed'}

---
"""
