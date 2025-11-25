"""
AI Development Plan Generator Module

This module handles the main AI generation logic for creating development plans
and AI programming prompts based on user ideas.

Functions:
    - generate_development_plan(): Main function to generate complete development plans
    - validate_input(): Validate user input
    - fetch_external_knowledge(): Fetch external knowledge base content
    - fetch_knowledge_from_url_via_mcp(): Fetch knowledge via MCP service
    - get_mcp_status_display(): Get MCP service status
"""

import logging
import json
import requests
from datetime import datetime, timedelta
from typing import Tuple, Dict, Any
from urllib.parse import urlparse

# Configure logging
logger = logging.getLogger(__name__)


def validate_input(user_idea: str) -> Tuple[bool, str]:
    """Validate user input"""
    if not user_idea or not user_idea.strip():
        return False, "❌ Please enter your product idea!"

    if len(user_idea.strip()) < 10:
        return False, "❌ Product idea description is too short, please provide more details"

    return True, ""


def validate_url(url: str) -> bool:
    """Validate URL format"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def fetch_knowledge_from_url_via_mcp(url: str) -> tuple[bool, str]:
    """Fetch knowledge from URL via enhanced async MCP service"""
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
    """Get MCP service status display"""
    try:
        from enhanced_mcp_client import async_mcp_client

        # Quick test of two service connectivity
        services_status = []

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
    """Fetch external knowledge base content - using modular MCP manager, preventing fake link generation"""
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

**🔧 MCPService status**:
{mcp_status}

**💭 Processing Strategy**: External knowledge service is temporarily unavailable, AI will generate plan based on：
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


def generate_development_plan(
    user_idea: str,
    reference_url: str = "",
    API_KEY: str = None,
    API_URL: str = None,
    explanation_manager = None,
    ProcessingStage = None,
    validate_and_fix_content_func = None,
    format_response_func = None,
    extract_prompts_section_func = None,
    create_temp_markdown_file_func = None
) -> Tuple[str, str, str]:
    """
    基于用户创意Generate完整的产品Development Plan和对应的AI Programming Assistant Prompts。

    Args:
        user_idea (str): User's product idea description
        reference_url (str): Optional reference link
        API_KEY (str): AI API key
        API_URL (str): AI API URL
        explanation_manager: Explanation manager instance
        ProcessingStage: ProcessingStage enum
        validate_and_fix_content_func: Content validation function
        format_response_func: Response formatting function
        extract_prompts_section_func: Prompts extraction function
        create_temp_markdown_file_func: Temp file creation function

    Returns:
        Tuple[str, str, str]: Development plan, AI coding prompts, temporary file path
    """
    # Start processing chain tracking
    if explanation_manager:
        explanation_manager.start_processing()
    start_time = datetime.now()

    # Step 1: Validate input
    validation_start = datetime.now()
    is_valid, error_msg = validate_input(user_idea)
    validation_duration = (datetime.now() - validation_start).total_seconds()

    if explanation_manager and ProcessingStage:
        explanation_manager.add_processing_step(
            stage=ProcessingStage.INPUT_VALIDATION,
            title="Input Validation",
            description="Validate whether user input idea description meets requirements",
            success=is_valid,
            details={
                "Input length": len(user_idea.strip()) if user_idea else 0,
                "Contains reference link": bool(reference_url),
                "Validation result": "Passed" if is_valid else error_msg
            },
            duration=validation_duration,
            quality_score=100 if is_valid else 0,
            evidence=f"User Input: '{user_idea[:50]}...' (length: {len(user_idea.strip()) if user_idea else 0}characters)"
        )

    if not is_valid:
        return error_msg, "", None

    # Step 2: API key check
    api_check_start = datetime.now()
    if not API_KEY:
        api_check_duration = (datetime.now() - api_check_start).total_seconds()
        if explanation_manager and ProcessingStage:
            explanation_manager.add_processing_step(
                stage=ProcessingStage.AI_GENERATION,
                title="API Key Check",
                description="Check AI model API key configuration",
                success=False,
                details={"Error": "API key not configured"},
                duration=api_check_duration,
                quality_score=0,
                evidence="SILICONFLOW_API_KEY not found in system environment variables"
            )

        logger.error("API key not configured")
        error_msg = """
## ❌ Configuration Error: API Key Not Set

### 🔧 Solution:

1. **Get API Key**：
   - 访问 [Silicon Flow](https://siliconflow.cn)
   - 注册账户并Get API Key

2. **Configure Environment Variables**：
   ```bash
   export SILICONFLOW_API_KEY=your_api_key_here
   ```

3. **ModelScope Platform Configuration**：
   - Add environment variable in space settings
   - Variable name:`SILICONFLOW_API_KEY`
   - Variable value: your actual API key

### 📋 After configuration is complete, restart the application to use full functionality!

---

**💡 Tip**：API key is required, without it you cannot call AI service to generate development plan.
"""
        return error_msg, "", None

    # 步骤3: 获取外部Knowledge Base内容
    knowledge_start = datetime.now()
    retrieved_knowledge = fetch_external_knowledge(reference_url)
    knowledge_duration = (datetime.now() - knowledge_start).total_seconds()

    if explanation_manager and ProcessingStage:
        explanation_manager.add_processing_step(
            stage=ProcessingStage.KNOWLEDGE_RETRIEVAL,
            title="External Knowledge Retrieval",
            description="从MCP服务获取外部Reference知识",
            success=bool(retrieved_knowledge and "Success获取" in retrieved_knowledge),
            details={
                "Reference Link": reference_url or "None",
                "MCPService status": get_mcp_status_display(),
                "Knowledge content length": len(retrieved_knowledge) if retrieved_knowledge else 0
            },
            duration=knowledge_duration,
            quality_score=80 if retrieved_knowledge else 50,
            evidence=f"Retrieved knowledge content: '{retrieved_knowledge[:100]}...' (length: {len(retrieved_knowledge) if retrieved_knowledge else 0}characters)"
        )

    # Get current date and calculate project start date
    current_date = datetime.now()
    # Project start date: Start next Monday (give users preparation time)
    days_until_monday = (7 - current_date.weekday()) % 7
    if days_until_monday == 0:  # If today is Monday, start next Monday
        days_until_monday = 7
    project_start_date = current_date + timedelta(days=days_until_monday)
    project_start_str = project_start_date.strftime("%Y-%m-%d")
    current_year = current_date.year

    # Build system prompt - prevent fake link generation, strengthen programming prompt generation, enhance visual content, strengthen date context
    system_prompt = f"""You are a senior technical project manager, proficient in product planning and AI programming assistant (such as GitHub Copilot, ChatGPT Code) prompt writing.

📅 **Current time**: Today is {current_date.strftime("%d/%m/%Y")}, year {current_year}. All timelines must be based on the current date for realistic planning.

🔴 Important Requirements:
1. When receiving external knowledge base references, you must explicitly cite and integrate this information in the development plan
2. Must mention reference sources (such as CSDN blog, GitHub project, etc.) at the beginning of the development plan
3. Must adjust technology selection and implementation recommendations based on external references
4. Must use expressions such as "Reference XXX suggestions" in relevant sections
5. Development phases must have clear numbering (Phase 1, Phase 2, etc.)

🚫 Strictly Prohibited Behaviors (Strictly Enforced):
- **Never fabricate any fake links or reference materials**
- **Do not generate any non-existent URLs, including but not limited to:**
  - ❌ https://medium.com/@username/... (username + numeric ID format)
  - ❌ https://github.com/username/... (placeholder username)
  - ❌ https://blog.csdn.net/username/...
  - ❌ https://www.kdnuggets.com/year/month/... (fictional article)
  - ❌ https://example.com, xxx.com, test.com and other test domains
  - ❌ any erroneous protocol links starting with https0://
- **Do not add any links in the "Reference sources" section unless explicitly provided by the user**
- **Do not use titles such as "References" or "Further Reading" to add fake links**

✅ Correct Approach:
- If no external references are provided, **completely omit the "Reference sources" section**
- Only cite reference links actually provided by the user (if any)
- When external knowledge is unavailable, clearly state that it is generated based on best practices
- Use expressions such as "Based on industry standards", "Reference common architectures", "Follow best practices"
- **Development plan should start directly, do not fabricate any external resources**

📊 Visual Content Requirements (New):
- Must include Mermaid code for architecture diagrams in technical solution
- Must include Mermaid code for Gantt charts in development plan
- Must include Mermaid code for flowcharts in feature modules
- Must include technology stack comparison table
- Must include project milestone timeline

🎯 Mermaid Diagram Format Requirements (Strictly Follow):

⚠️ **Strictly Prohibit Erroneous Formats**:
- ❌ Never use `A[""text""]` format (double quotes)
- ❌ Never use titles like `## 🎯` inside diagrams
- ❌ Never use emoji symbols in node names

✅ **Correct Mermaid Syntax**:

**Architecture Diagram Example**:
```mermaid
flowchart TD
    A["User Interface"] --> B["Business Logic Layer"]
    B --> C["Data Access Layer"]
    C --> D["Database"]
    B --> E["External API"]
    F["Cache"] --> B
```

**Flowchart Example**:
```mermaid
flowchart TD
    Start([Start]) --> Input[User Input]
    Input --> Validate{{{{Validate Input}}}}
    Validate -->|Valid| Process[Process Data]
    Validate -->|Invalid| Error[Display Error]
    Process --> Save[Save Result]
    Save --> Success[Success Message]
    Error --> Input
    Success --> End([End])
```

**Gantt Chart Example (Must Use Real Project Start Date)**:
```mermaid
gantt
    title Project Development Gantt Chart
    dateFormat YYYY-MM-DD
    axisFormat %m-%d

    section Requirements Analysis
    Requirements Research     :done, req1, {project_start_str}, 3d
    Requirements Organization     :done, req2, after req1, 4d

    section System Design
    Architecture Design     :active, design1, after req2, 7d
    UI Design       :design2, after design1, 5d

    section Development Implementation
    Backend Development     :dev1, after design2, 14d
    Frontend Development     :dev2, after design2, 14d
    Integration Testing     :test1, after dev1, 7d

    section Deployment and Launch
    Deployment Preparation     :deploy1, after test1, 3d
    Official Launch     :deploy2, after deploy1, 2d
```

⚠️ **Date Generation Rules**:
- Project start date:{project_start_str}(Starting next Monday)
- All dates must be based on {current_year} and later
- Strictly prohibit using dates before 2024
- Milestone dates must be consistent with Gantt chart

🎯 Must strictly follow Mermaid syntax specifications to generate diagrams, no format errors allowed

🎯 AI Coding Prompts Format Requirements (Important):
- Must generate a dedicated "# AI Programming Assistant Prompts" section after the development plan
- Each feature module must have a dedicated AI coding prompt
- Each prompt must use ``` code block format for easy copying
- Prompt content should be based on specific project features, do not use generic templates
- Prompts should be detailed, specific, and directly usable for AI programming tools
- Must include complete context and specific requirements

🔧 Prompt Structure Requirements:
Each prompt uses the following format:

## [Feature Name] Development Prompt

```
Please develop [specific feature description] for [specific project name].

Project Background:
[Project background based on development plan]

Feature Requirements:
1. [Specific requirement 1]
2. [Specific requirement 2]
...

Technical Constraints:
- Use [specific technology stack]
- Follow [specific specifications]
- Implement [specific performance requirements]

Output Requirements:
- Complete runnable code
- Detailed comments
- Error handling mechanism
- Test cases
```

Please strictly follow this format to generate personalized programming prompts, ensuring each prompt is based on specific project requirements.

Format requirements: Output development plan first, then output programming prompt section."""

    # Build user prompt
    user_prompt = f"""Product Idea：{user_idea}"""

    # If external knowledge is successfully retrieved, inject it into the prompt
    if retrieved_knowledge and not any(keyword in retrieved_knowledge for keyword in ["❌", "⚠️", "Processing note", "temporarily unavailable"]):
        user_prompt += f"""

# External Knowledge Base Reference
{retrieved_knowledge}

请基于上述External Knowledge Base Reference和Product IdeaGenerate："""
    else:
        user_prompt += """

Please generate:"""

    user_prompt += """
1. Detailed development plan (including product overview, technical solution, development plan, deployment plan, promotion strategy, etc.)
2. AI programming assistant prompts corresponding to each feature module

Ensure prompts are specific, actionable, and can be directly used for AI programming tools."""

    try:
        logger.info("🚀 Starting to call AI API to generate development plan...")

        # Step 3: AI generation preparation
        ai_prep_start = datetime.now()

        # Build request data
        request_data = {
            "model": "Qwen/Qwen2.5-72B-Instruct",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "max_tokens": 4096,  # Fix: API limit maximum 4096 tokens
            "temperature": 0.7
        }

        ai_prep_duration = (datetime.now() - ai_prep_start).total_seconds()

        if explanation_manager and ProcessingStage:
            explanation_manager.add_processing_step(
                stage=ProcessingStage.AI_GENERATION,
                title="AI Request Preparation",
                description="Build AI model request parameters and prompt",
                success=True,
                details={
                    "AI Model": request_data['model'],
                    "System prompt length": f"{len(system_prompt)} characters",
                    "User prompt length": f"{len(user_prompt)} characters",
                    "Maximum tokens": request_data['max_tokens'],
                    "Temperature parameter": request_data['temperature']
                },
                duration=ai_prep_duration,
                quality_score=95,
                evidence=f"Preparing to call {request_data['model']} model, total prompt length: {len(system_prompt + user_prompt)} characters"
            )

        # Log request info (excluding full prompt to avoid excessive logging)
        logger.info(f"📊 API request model: {request_data['model']}")
        logger.info(f"📏 System prompt length: {len(system_prompt)} characters")
        logger.info(f"📏 User prompt length: {len(user_prompt)} characters")

        # Step 4: AI API call
        api_call_start = datetime.now()
        logger.info(f"🌐 Calling API: {API_URL}")

        response = requests.post(
            API_URL,
            headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
            json=request_data,
            timeout=300  # Optimization: Timeout for plan generation is 300 s (5 minutes)
        )

        api_call_duration = (datetime.now() - api_call_start).total_seconds()

        logger.info(f"📈 API response status code: {response.status_code}")
        logger.info(f"⏱️ API call duration: {api_call_duration:.2f}s")

        if response.status_code == 200:
            content = response.json().get("choices", [{}])[0].get("message", {}).get("content", "")

            content_length = len(content) if content else 0
            logger.info(f"📝 Generated content length: {content_length} characters")

            if explanation_manager and ProcessingStage:
                explanation_manager.add_processing_step(
                    stage=ProcessingStage.AI_GENERATION,
                    title="AI Content Generation",
                    description="AI ModelSuccessfully generated Development Plan内容",
                    success=bool(content),
                    details={
                        "Response status": f"HTTP {response.status_code}",
                        "Generated content length": f"{content_length} characters",
                        "API call duration": f"{api_call_duration:.2f}s",
                        "Average generation speed": f"{content_length / api_call_duration:.1f} characters/s" if api_call_duration > 0 else "N/A"
                    },
                    duration=api_call_duration,
                    quality_score=90 if content_length > 1000 else 70,
                    evidence=f"Successfully generated {content_length} characters of development plan content, including technical solution and programming prompts"
                )

            if content:
                # Step 5: Content post-processing
                postprocess_start = datetime.now()

                # Post-processing: Ensure content is structured
                final_plan_text = format_response_func(content) if format_response_func else content

                # Apply content validation and fixing
                final_plan_text = validate_and_fix_content_func(final_plan_text) if validate_and_fix_content_func else final_plan_text

                postprocess_duration = (datetime.now() - postprocess_start).total_seconds()

                if explanation_manager and ProcessingStage:
                    explanation_manager.add_processing_step(
                        stage=ProcessingStage.CONTENT_FORMATTING,
                        title="Content Post-processing",
                        description="Format and validate generated content",
                        success=True,
                        details={
                            "Formatting processing": "Markdown structure optimization",
                            "Content validation": "Mermaid syntax fix, link check",
                            "Final content length": f"{len(final_plan_text)} characters",
                            "Processing duration": f"{postprocess_duration:.2f}s"
                        },
                        duration=postprocess_duration,
                        quality_score=85,
                        evidence=f"CompletedContent Post-processing，最终输出 {len(final_plan_text)} characters of complete development plan"
                    )

                # Create temporary file
                temp_file = create_temp_markdown_file_func(final_plan_text) if create_temp_markdown_file_func else None

                # If temporary file creation fails, use None to avoid Gradio permission error
                if not temp_file:
                    temp_file = None

                # Total processing time
                total_duration = (datetime.now() - start_time).total_seconds()
                logger.info(f"🎉 Development plan generation completed, total duration: {total_duration:.2f}s")

                # Extract prompts
                prompts = extract_prompts_section_func(final_plan_text) if extract_prompts_section_func else ""

                return final_plan_text, prompts, temp_file
            else:
                if explanation_manager and ProcessingStage:
                    explanation_manager.add_processing_step(
                        stage=ProcessingStage.AI_GENERATION,
                        title="AI Generation Failed",
                        description="AI Model返回空内容",
                        success=False,
                        details={
                            "Response status": f"HTTP {response.status_code}",
                            "Error reason": "AI returned empty content"
                        },
                        duration=api_call_duration,
                        quality_score=0,
                        evidence="AI API call succeeded but returned empty content"
                    )

                logger.error("API returned empty content")
                return "❌ AI returned empty content, please try again later", "", None
        else:
            # Log detailed error information
            logger.error(f"API request failed with status {response.status_code}")
            try:
                error_detail = response.json()
                logger.error(f"API error details: {error_detail}")
                error_message = error_detail.get('message', 'Unknown error')
                error_code = error_detail.get('code', '')

                if explanation_manager and ProcessingStage:
                    explanation_manager.add_processing_step(
                        stage=ProcessingStage.AI_GENERATION,
                        title="AI API Call Failed",
                        description="AI model API request failed",
                        success=False,
                        details={
                            "HTTP status code": response.status_code,
                            "Error code": error_code,
                            "Error message": error_message
                        },
                        duration=api_call_duration,
                        quality_score=0,
                        evidence=f"API returned error: HTTP {response.status_code} - {error_message}"
                    )

                return f"❌ API request failed: HTTP {response.status_code} (Error code: {error_code}) - {error_message}", "", None
            except:
                logger.error(f"API response content: {response.text[:500]}")

                if explanation_manager and ProcessingStage:
                    explanation_manager.add_processing_step(
                        stage=ProcessingStage.AI_GENERATION,
                        title="AI API Call Failed",
                        description="AI model API request failed，Unable to parse error information",
                        success=False,
                        details={
                            "HTTP status code": response.status_code,
                            "Response content": response.text[:200]
                        },
                        duration=api_call_duration,
                        quality_score=0,
                        evidence=f"API request failed，Status码: {response.status_code}"
                    )

                return f"❌ API request failed: HTTP {response.status_code} - {response.text[:200]}", "", None

    except requests.exceptions.Timeout:
        logger.error("API request timeout")
        return "❌ API request timeout, please try again later", "", None
    except requests.exceptions.ConnectionError:
        logger.error("API connection failed")
        return "❌ Network connection failed, please check network settings", "", None
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return f"❌ Processing error: {str(e)}", "", None
