#!/usr/bin/env python3
"""
TestWeaver.AI - Comprehensive Test Case Generation and Automation Tool
Azure OpenAI Integration with Enhanced UI
"""
import json
import logging
import os
import re
import tempfile
import uuid
import json
import requests
import base64
import zipfile
from datetime import datetime
from urllib.parse import urljoin

from dotenv import load_dotenv
from flask import (
    Flask,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
    flash,
)
from openai import AzureOpenAI
from azure.identity import DefaultAzureCredential, get_bearer_token_provider

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY') or 'dev-secret-for-testing-only'
if not os.getenv('FLASK_SECRET_KEY') and not app.debug:
    app.logger.warning('Using default SECRET_KEY - set FLASK_SECRET_KEY for production')

# Azure OpenAI configuration from environment variables
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT", "https://oai-fnol-cel-sit-02.openai.azure.com/")
AZURE_OPENAI_MODEL = os.getenv("AZURE_OPENAI_MODEL", "gpt-5-mini")
AZURE_OPENAI_DEPLOYMENT = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5-mini-test")
AZURE_OPENAI_API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-12-01-preview")

# Initialize Azure OpenAI client with Managed Identity
try:
    token_provider = get_bearer_token_provider(
        DefaultAzureCredential(), 
        "https://cognitiveservices.azure.com/.default"
    )
    
    client = AzureOpenAI(
        api_version=AZURE_OPENAI_API_VERSION,
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        azure_ad_token_provider=token_provider,
    )
    app.logger.info("✅ Azure OpenAI client initialized successfully with Managed Identity")
except Exception as e:
    app.logger.error(f"❌ Failed to initialize Azure OpenAI client: {e}")
    client = None

# Authentication Configuration
DEMO_USERS = {
    "demo@testweaver.ai": {
        "password": "demo2024",
        "name": "Demo User",
        "role": "demo",
        "company": "TestWeaver.AI"
    },
    "admin@testweaver.ai": {
        "password": "admin2024",
        "name": "Admin User", 
        "role": "admin",
        "company": "TestWeaver.AI"
    }
}

# Create necessary directories
os.makedirs("static/downloads", exist_ok=True)
os.makedirs("generated/scenarios", exist_ok=True)
os.makedirs("generated/testcases", exist_ok=True)
os.makedirs("generated/scripts", exist_ok=True)
os.makedirs("generated/reports", exist_ok=True)
os.makedirs("generated/sessions", exist_ok=True)

# Simple CORS handling
@app.after_request
def after_request(response):
    response.headers.add("Access-Control-Allow-Origin", "*")
    response.headers.add("Access-Control-Allow-Headers", "Content-Type,Authorization")
    response.headers.add("Access-Control-Allow-Methods", "GET,PUT,POST,DELETE,OPTIONS")
    return response

# Authentication helper functions
def authenticate_user(email, password):
    """Authenticate user with email and password"""
    if email in DEMO_USERS:
        user = DEMO_USERS[email]
        if user["password"] == password:
            return user
    return None

def login_required(f):
    """Decorator to require authentication for routes"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('launch_page'))
        return f(*args, **kwargs)
    return decorated_function

def get_current_user():
    """Get current logged-in user info"""
    if 'user' in session:
        return session['user']
    return None

# Session management functions
def get_session_file_path(session_id):
    """Get file path for session data"""
    return f"generated/sessions/{session_id}.json"

def save_session_data_atomically(session_file, session_data):
    """Save session data atomically to prevent corruption"""
    temp_file = f"{session_file}.tmp"
    try:
        with open(temp_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        os.replace(temp_file, session_file)
        app.logger.info(f"Session data saved to {session_file}")
        return True
    except Exception as e:
        app.logger.error(f"Failed to save session data to {session_file}: {e}")
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except Exception:
            pass
        return False

def init_session():
    """Initialize session with default values if not exists"""
    if "session_id" not in session:
        session["session_id"] = str(uuid.uuid4())
        session.permanent = True
    
    session_id = session["session_id"]
    session_file = get_session_file_path(session_id)
    
    # Try to load existing session data from file
    if os.path.exists(session_file):
        try:
            with open(session_file, 'r') as f:
                session_data = json.load(f)
                app.logger.info(f"Loaded session data from {session_file}")
                return session_data
        except (json.JSONDecodeError, IOError) as e:
            app.logger.warning(f"Failed to load session file {session_file}: {e}")
    
    # Create new session data
    session_data = {
        "user_story": "",
        "acceptance_criteria": "",
        "test_types": [],
        "scenarios": [],
        "test_cases": [],
        "scripts": [],
        "session_id": session_id,
    }
    
    # Save to file atomically
    save_session_data_atomically(session_file, session_data)
    return session_data

def get_session_data():
    """Get current session data"""
    return init_session()

def update_session_data(key, value):
    """Update specific session data"""
    session_data = init_session()
    session_data[key] = value
    
    # Save updated data to file atomically
    session_id = session.get("session_id")
    if session_id:
        session_file = get_session_file_path(session_id)
        save_session_data_atomically(session_file, session_data)
        app.logger.info(f"Updated session data: {key} for session {session_id}")

# Test type configurations
TEST_TYPES = {
    "unit": "Unit Testing",
    "system": "System Testing",
    "e2e": "End-to-End Testing",
    "performance": "Performance Testing",
    "accessibility": "Accessibility Testing",
    "crossbrowser": "Cross-Browser Testing",
    "all": "All Test Types",
}

# Azure OpenAI AI Generation Functions
def generate_ai_scenarios(user_story, acceptance_criteria, test_types, testing_culture="traditional"):
    """Generate test scenarios using Azure OpenAI"""
    scenarios = []

    # Check if any AI provider is available
    provider = session.get("ai_provider", "azure")
    if provider == "azure" and not client:
        app.logger.error("Azure OpenAI client not available, using mock data")
        return generate_mock_scenarios(user_story, acceptance_criteria, test_types)
    elif provider == "openrouter" and not session.get("openrouter_api_key"):
        app.logger.error("OpenRouter configured but no API key available, using mock data")
        return generate_mock_scenarios(user_story, acceptance_criteria, test_types)

    for test_type in test_types:
        if test_type == "all":
            continue
        try:
            if testing_culture == "bdd":
                prompt = f"""
You are an expert QA engineer specializing in BDD (Behavior-Driven Development). Generate detailed test scenarios for {TEST_TYPES[test_type]} based on:

User Story: {user_story}
Acceptance Criteria: {acceptance_criteria}

Generate 2-3 comprehensive BDD test scenarios for {TEST_TYPES[test_type]}. For each scenario, provide:
1. Title (concise and descriptive in BDD style)
2. Description (detailed explanation using BDD language)
3. Priority (High/Medium/Low)
4. Preconditions (Given statements - what needs to be set up)
5. Test Steps (Given-When-Then format with 3-5 specific steps)
6. Expected Result (Then statements - what should happen)

Format as JSON array with this structure:
[
{{
"title": "Feature: [Feature name] - Scenario: [Scenario name]",
"description": "As a [user type], I want [functionality] so that [benefit]",
"priority": "High/Medium/Low",
"preconditions": "Given [initial context or state]",
"steps": [
  "Given [context or initial state]",
  "When [action or event]", 
  "Then [expected outcome]",
  "And [additional conditions if needed]"
],
"expected_result": "Then [overall expected outcome]"
}}
]

Use proper BDD language with Given-When-Then structure. Focus on behavior and user outcomes rather than technical implementation.
"""
            else:
                prompt = f"""
You are an expert QA engineer. Generate detailed test scenarios for {TEST_TYPES[test_type]} based on:

User Story: {user_story}
Acceptance Criteria: {acceptance_criteria}

Generate 2-3 comprehensive test scenarios for {TEST_TYPES[test_type]}. For each scenario, provide:
1. Title (concise and descriptive)
2. Description (detailed explanation)
3. Priority (High/Medium/Low)
4. Preconditions (what needs to be set up)
5. Test Steps (3-5 specific steps)
6. Expected Result (what should happen)

Format as JSON array with this structure:
[
{{
"title": "Scenario title",
"description": "Detailed description",
"priority": "High/Medium/Low",
"preconditions": "Setup requirements",
"steps": ["Step 1", "Step 2", "Step 3"],
"expected_result": "Expected outcome"
}}
]

Focus on realistic, actionable test scenarios that cover edge cases and real-world usage.
"""
            messages = [
                {
                    "role": "system",
                    "content": "You are a helpful assistant."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            ai_response = get_ai_response(messages, 16384)

            try:
                if ai_response is None:
                    raise ValueError("AI response is None")
                json_match = re.search(r"\[.*\]", ai_response if ai_response is not None else "", re.DOTALL)
                if json_match:
                    ai_scenarios = json.loads(json_match.group())
                    for ai_scenario in ai_scenarios:
                        scenario = {
                            "id": str(uuid.uuid4()),
                            "title": ai_scenario.get("title", f"{TEST_TYPES[test_type]} Scenario"),
                            "description": ai_scenario.get("description", "AI generated scenario"),
                            "test_type": test_type,
                            "priority": ai_scenario.get("priority", "Medium"),
                            "preconditions": ai_scenario.get("preconditions", "System ready"),
                            "steps": ai_scenario.get("steps", ["Execute test"]),
                            "expected_result": ai_scenario.get("expected_result", "Test passes"),
                            "created_at": datetime.now().isoformat(),
                        }
                        scenarios.append(scenario)
                else:
                    desc = ai_response if ai_response is not None else "No response"
                    scenario = {
                        "id": str(uuid.uuid4()),
                        "title": f"{TEST_TYPES[test_type]} Scenario",
                        "description": (desc[:200] + "..." if isinstance(desc, str) and len(desc) > 200 else desc),
                        "test_type": test_type,
                        "priority": "Medium",
                        "preconditions": "System ready for testing",
                        "steps": ["Execute test based on AI guidance"],
                        "expected_result": "Test completes successfully",
                        "created_at": datetime.now().isoformat(),
                    }
                    scenarios.append(scenario)
            except (json.JSONDecodeError, ValueError):
                desc = ai_response if ai_response is not None else "No response"
                scenario = {
                    "id": str(uuid.uuid4()),
                    "title": f"{TEST_TYPES[test_type]} Scenario (AI Generated)",
                    "description": (desc[:200] + "..." if isinstance(desc, str) and len(desc) > 200 else desc),
                    "test_type": test_type,
                    "priority": "Medium",
                    "preconditions": "System ready for testing",
                    "steps": ["Execute test based on AI guidance"],
                    "expected_result": "Test completes successfully",
                    "created_at": datetime.now().isoformat(),
                }
                scenarios.append(scenario)
        except Exception as e:
            app.logger.error(f"AI scenario generation failed for {test_type}: {str(e)}")
            scenario = {
                "id": str(uuid.uuid4()),
                "title": f"{TEST_TYPES[test_type]} Scenario (Fallback)",
                "description": f"Generated scenario for {user_story[:100]}...",
                "test_type": test_type,
                "priority": "Medium",
                "preconditions": "System ready for testing",
                "steps": ["Execute test procedures", "Validate results"],
                "expected_result": "Test passes successfully",
                "created_at": datetime.now().isoformat(),
            }
            scenarios.append(scenario)
    return scenarios

def generate_test_cases_from_scenarios(scenarios, testing_culture="traditional"):
    """Generate detailed test cases from scenarios using Azure OpenAI"""
    test_cases = []

    # Check if any AI provider is available
    provider = session.get("ai_provider", "azure")
    if provider == "azure" and not client:
        app.logger.error("Azure OpenAI client not available, using mock data")
        return generate_mock_test_cases(scenarios)
    elif provider == "openrouter" and not session.get("openrouter_api_key"):
        app.logger.error("OpenRouter configured but no API key available, using mock data")
        return generate_mock_test_cases(scenarios)

    for scenario in scenarios:
        try:
            if testing_culture == "bdd":
                prompt = f"""
You are an expert QA engineer specializing in BDD (Behavior-Driven Development). Generate detailed BDD test cases for this scenario:

Scenario: {scenario['title']}
Description: {scenario['description']}
Test Type: {scenario['test_type']}
Priority: {scenario['priority']}
Preconditions: {scenario['preconditions']}
Steps: {', '.join(scenario['steps'])}
Expected Result: {scenario['expected_result']}

Generate 2-3 comprehensive BDD test cases for this scenario. For each test case, provide:
1. Title (BDD style: "Feature: [Feature] - Scenario: [Scenario]")
2. Description (BDD user story format: "As a [user], I want [goal] so that [benefit]")
3. Preconditions (Given statements)
4. Test Steps (Given-When-Then format with detailed actions)
5. Expected Result (Then statements)
6. Test Data (any specific data needed)

Format as JSON array:
[
{{
"title": "Feature: [Feature name] - Scenario: [Test scenario name]",
"description": "As a [user type], I want [functionality] so that [benefit]",
"preconditions": "Given [initial context or state]",
"test_steps": [
{{"step_no": 1, "action": "Given [context or initial state]", "expected": "Then [expected state]"}},
{{"step_no": 2, "action": "When [action or event]", "expected": "Then [expected outcome]"}},
{{"step_no": 3, "action": "And [additional action if needed]", "expected": "Then [additional expected outcome]"}}
],
"expected_result": "Then [overall expected outcome]",
"test_data": "Given [specific test data needed]"
}}
]

Use proper BDD language with Given-When-Then structure. Focus on behavior and user outcomes.
"""
            else:
                prompt = f"""
You are an expert QA engineer. Generate detailed test cases for this scenario:

Scenario: {scenario['title']}
Description: {scenario['description']}
Test Type: {scenario['test_type']}
Priority: {scenario['priority']}
Preconditions: {scenario['preconditions']}
Steps: {', '.join(scenario['steps'])}
Expected Result: {scenario['expected_result']}

Generate 2-3 comprehensive test cases for this scenario. For each test case, provide:
1. Title (specific and descriptive)
2. Description (what this test validates)
3. Preconditions (setup requirements)
4. Test Steps (detailed step-by-step actions with expected results)
5. Expected Result (overall outcome)
6. Test Data (any specific data needed)

Format as JSON array:
[
{{
"title": "Test case title",
"description": "What this test validates",
"preconditions": "Setup requirements",
"test_steps": [
{{"step_no": 1, "action": "Action to perform", "expected": "Expected result"}},
{{"step_no": 2, "action": "Next action", "expected": "Expected result"}}
],
"expected_result": "Overall expected outcome",
"test_data": "Required test data"
}}
]

Make test cases specific, actionable, and comprehensive.
"""
            messages = [{
                "role": "user",
                "content": prompt
            }]
            ai_response = get_ai_response(messages, 16384)

            try:
                if ai_response is None:
                    raise ValueError("AI response is None")
                json_match = re.search(r"\[.*\]", ai_response if ai_response is not None else "", re.DOTALL)
                if json_match:
                    ai_test_cases = json.loads(json_match.group())
                    for i, ai_test_case in enumerate(ai_test_cases):
                        test_case = {
                            "id": str(uuid.uuid4()),
                            "scenario_id": scenario["id"],
                            "title": ai_test_case.get(
                                "title",
                                f"TC_{scenario['test_type'].upper()}_{i+1:03d}: {scenario['title']}",
                            ),
                            "description": ai_test_case.get(
                                "description",
                                f"Test case for {scenario['title']}"),
                            "test_type": scenario["test_type"],
                            "priority": scenario["priority"],
                            "preconditions": ai_test_case.get("preconditions", scenario["preconditions"]),
                            "test_steps": ai_test_case.get(
                                "test_steps",
                                [{
                                    "step_no": 1,
                                    "action": "Execute test",
                                    "expected": "Test passes"
                                }],
                            ),
                            "expected_result": ai_test_case.get("expected_result", scenario["expected_result"]),
                            "test_data": ai_test_case.get("test_data", "Test data as needed"),
                            "created_at": datetime.now().isoformat(),
                        }
                        test_cases.append(test_case)
                else:
                    desc = ai_response if ai_response is not None else "No response"
                    test_case = {
                        "id": str(uuid.uuid4()),
                        "scenario_id": scenario["id"],
                        "title": (f"TC_{scenario['test_type'].upper()}_001: "
                                  f"{scenario['title']} (AI Generated)"),
                        "description": (desc[:200] + "..." if isinstance(desc, str) and len(desc) > 200 else desc),
                        "test_type": scenario["test_type"],
                        "priority": scenario["priority"],
                        "preconditions": scenario["preconditions"],
                        "test_steps": [{
                            "step_no": 1,
                            "action": "Execute test based on AI guidance",
                            "expected": "Test completes",
                        }],
                        "expected_result": scenario["expected_result"],
                        "test_data": "AI generated test data",
                        "created_at": datetime.now().isoformat(),
                    }
                    test_cases.append(test_case)
            except (json.JSONDecodeError, ValueError):
                desc = ai_response if ai_response is not None else "No response"
                test_case = {
                    "id": str(uuid.uuid4()),
                    "scenario_id": scenario["id"],
                    "title": (f"TC_{scenario['test_type'].upper()}_001: "
                              f"{scenario['title']} (AI Generated)"),
                    "description": (desc[:200] + "..." if isinstance(desc, str) and len(desc) > 200 else desc),
                    "test_type": scenario["test_type"],
                    "priority": scenario["priority"],
                    "preconditions": scenario["preconditions"],
                    "test_steps": [{
                        "step_no": 1,
                        "action": "Execute test based on AI guidance",
                        "expected": "Test completes",
                    }],
                    "expected_result": scenario["expected_result"],
                    "test_data": "AI generated test data",
                    "created_at": datetime.now().isoformat(),
                }
                test_cases.append(test_case)
        except Exception as e:
            app.logger.error(f"AI test case generation failed for scenario '{scenario['title']}': {str(e)}")
            test_case = {
                "id": str(uuid.uuid4()),
                "scenario_id": scenario["id"],
                "title": f"TC_{scenario['test_type'].upper()}_001: {scenario['title']} (Fallback)",
                "description": f"Test case for {scenario['title']}",
                "test_type": scenario["test_type"],
                "priority": scenario["priority"],
                "preconditions": scenario["preconditions"],
                "test_steps": [
                    {
                        "step_no": 1,
                        "action": "Execute test procedures",
                        "expected": "Test completes"
                    },
                    {
                        "step_no": 2,
                        "action": "Validate results",
                        "expected": "Results are correct"
                    },
                ],
                "expected_result": scenario["expected_result"],
                "test_data": "Standard test data",
                "created_at": datetime.now().isoformat(),
            }
            test_cases.append(test_case)
    return test_cases

def generate_mock_scenarios(user_story, acceptance_criteria, test_types):
    """Fallback mock scenario generation"""
    scenarios = []
    for test_type in test_types:
        if test_type == "all":
            continue
        scenario_count = 3 if test_type in ["unit", "system"] else 2
        for i in range(scenario_count):
            scenario = {
                "id": str(uuid.uuid4()),
                "title": f"{TEST_TYPES[test_type]} Scenario {i+1}",
                "description": (f"Comprehensive {TEST_TYPES[test_type].lower()} "
                               f"scenario for: {user_story[:100]}..."),
                "test_type": test_type,
                "priority": ["High", "Medium", "Low"][i % 3],
                "preconditions": f"System is ready for {TEST_TYPES[test_type].lower()}",
                "steps": [
                    f"Step 1: Prepare {TEST_TYPES[test_type].lower()} environment",
                    f"Step 2: Execute {TEST_TYPES[test_type].lower()} procedures",
                    f"Step 3: Validate {TEST_TYPES[test_type].lower()} results",
                ],
                "expected_result": f"{TEST_TYPES[test_type]} passes successfully",
                "created_at": datetime.now().isoformat(),
            }
            scenarios.append(scenario)
    return scenarios

def generate_mock_test_cases(scenarios):
    """Fallback mock test case generation"""
    test_cases = []
    for scenario in scenarios:
        case_count = 2 if scenario["test_type"] in ["performance", "accessibility"] else 3
        for i in range(case_count):
            test_case = {
                "id": str(uuid.uuid4()),
                "scenario_id": scenario["id"],
                "title": (f"TC_{scenario['test_type'].upper()}_{i+1:03d}: "
                          f"{scenario['title']} - Case {i+1}"),
                "description": f"Detailed test case {i+1} for {scenario['title']}",
                "test_type": scenario["test_type"],
                "priority": scenario["priority"],
                "preconditions": scenario["preconditions"],
                "test_steps": [
                    {
                        "step_no": 1,
                        "action": f"Initialize {scenario['test_type']} test environment",
                        "expected": "Environment is properly set up",
                    },
                    {
                        "step_no": 2,
                        "action": f"Execute primary {scenario['test_type']} action",
                        "expected": "Action completes successfully",
                    },
                    {
                        "step_no": 3,
                        "action": f"Verify {scenario['test_type']} results",
                        "expected": "Results match expected criteria",
                    },
                ],
                "expected_result": scenario["expected_result"],
                "test_data": f"Test data for {scenario['test_type']} case {i+1}",
                "created_at": datetime.now().isoformat(),
            }
            test_cases.append(test_case)
    return test_cases

def generate_robot_scripts(test_cases, testing_culture="traditional"):
    """Generate Robot Framework automation scripts using AI"""
    scripts = []
    
    # Check if any AI provider is available
    provider = session.get("ai_provider", "azure")
    if provider == "azure" and not client:
        app.logger.error("Azure OpenAI client not available, using mock data")
        return generate_mock_robot_scripts(test_cases)
    elif provider == "openrouter" and not session.get("openrouter_api_key"):
        app.logger.error("OpenRouter configured but no API key available, using mock data")
        return generate_mock_robot_scripts(test_cases)
    
    # First, generate shared resource files
    resource_files = generate_robot_resources(test_cases, testing_culture)
    scripts.extend(resource_files)
    
    # Group test cases by test type for better organization
    test_cases_by_type = {}
    for test_case in test_cases:
        test_type = test_case.get('test_type', 'general')
        if test_type not in test_cases_by_type:
            test_cases_by_type[test_type] = []
        test_cases_by_type[test_type].append(test_case)
    
    # Generate test suite files for each test type
    for test_type, type_test_cases in test_cases_by_type.items():
        try:
            if testing_culture == "bdd":
                prompt = f"""
You are an expert Robot Framework automation engineer specializing in BDD. Convert these BDD test cases into Robot Framework test files using Browser Library best practices:

Test Cases for {test_type.upper()} Testing:
{json.dumps(type_test_cases, indent=2)}

Generate a Robot Framework test suite with the following requirements:

1. **BDD Structure**: Use Given-When-Then keywords that match the BDD test steps
2. **Browser Library**: Use robotframework-browser library for web automation
3. **Resource Files**: Import shared resources (BrowserKeywords.resource, UIElements.resource)
4. **Proper Structure**: Follow Robot Framework best practices
5. **Placeholder Locators**: Use placeholder locators like id=PLACEHOLDER_LOGIN_BUTTON, css=PLACEHOLDER_USERNAME_FIELD
6. **Keywords**: Create reusable keywords for common actions
7. **BDD Language**: Maintain Given-When-Then structure in keyword names

Format as a single Robot Framework .robot file with:
- Settings section with imports
- Variables section with test data
- Test Cases section with BDD-style test cases
- Keywords section with Given/When/Then keywords

Use this structure:
```robot
*** Settings ***
Library    Browser
Resource    ../resources/BrowserKeywords.resource
Resource    ../resources/UIElements.resource

*** Variables ***
${{BASE_URL}}    http://localhost:3000
${{TIMEOUT}}    10s

*** Test Cases ***
[Test case names in BDD format]

*** Keywords ***
[Given/When/Then keywords]
```

Make it production-ready with proper error handling and logging.
"""
            else:
                prompt = f"""
You are an expert Robot Framework automation engineer. Convert these test cases into Robot Framework test files using Browser Library best practices:

Test Cases for {test_type.upper()} Testing:
{json.dumps(type_test_cases, indent=2)}

Generate a Robot Framework test suite with the following requirements:

1. **Browser Library**: Use robotframework-browser library for web automation
2. **Resource Files**: Import shared resources (BrowserKeywords.resource, UIElements.resource)
3. **Proper Structure**: Follow Robot Framework best practices
4. **Placeholder Locators**: Use placeholder locators like id=PLACEHOLDER_LOGIN_BUTTON, css=PLACEHOLDER_USERNAME_FIELD
5. **Keywords**: Create reusable keywords for common actions
6. **Test Organization**: Group related test cases logically

Format as a single Robot Framework .robot file with:
- Settings section with imports
- Variables section with test data
- Test Cases section
- Keywords section with reusable keywords

Use this structure:
```robot
*** Settings ***
Library    Browser
Resource    ../resources/BrowserKeywords.resource
Resource    ../resources/UIElements.resource

*** Variables ***
${{BASE_URL}}    http://localhost:3000
${{TIMEOUT}}    10s

*** Test Cases ***
[Test case names]

*** Keywords ***
[Reusable keywords]
Make it production-ready with proper error handling and logging.
"""
            
            messages = [{
                "role": "user",
                "content": prompt
            }]
            ai_response = get_ai_response(messages, 16384)
            
            if ai_response:
                # Extract Robot Framework code from AI response
                robot_code = extract_robot_code(ai_response)
                if robot_code:
                    script = {
                        "id": str(uuid.uuid4()),
                        "filename": f"{test_type.title()}Tests.robot",
                        "content": robot_code,
                        "test_type": test_type,
                        "file_type": "test_suite",
                        "created_at": datetime.now().isoformat(),
                    }
                    scripts.append(script)
                    
        except Exception as e:
            app.logger.error(f"Error generating Robot script for {test_type}: {e}")
            # Fallback to basic script generation
            fallback_script = generate_fallback_robot_script(type_test_cases, test_type)
            scripts.append(fallback_script)
    
    return scripts

def generate_robot_resources(test_cases, testing_culture="traditional"):
    """Generate shared Robot Framework resource files"""
    resources = []
    
    # Check if any AI provider is available
    provider = session.get("ai_provider", "azure")
    if provider == "azure" and not client:
        return generate_mock_robot_resources()
    elif provider == "openrouter" and not session.get("openrouter_api_key"):
        return generate_mock_robot_resources()
    
    try:
        # Generate BrowserKeywords.resource
        browser_keywords_prompt = f"""
Generate a Robot Framework resource file called BrowserKeywords.resource with reusable browser automation keywords.

Based on these test cases, create common browser keywords that can be reused:
{json.dumps([tc.get('test_steps', []) for tc in test_cases[:3]], indent=2)}

Testing Culture: {testing_culture.upper()}

Create keywords for:
1. Browser setup and teardown
2. Common navigation actions
3. Form interactions (input, click, select)
4. Verification keywords
5. Wait and synchronization keywords
{"6. BDD-style Given/When/Then keywords" if testing_culture == "bdd" else "6. Standard action keywords"}

Format as a Robot Framework resource file:
```robot
*** Settings ***
Library    Browser
Library    Collections
Library    String

*** Variables ***
${{DEFAULT_TIMEOUT}}    10s
${{BROWSER_TYPE}}    chromium

*** Keywords ***
[Your keywords here]
```

Use placeholder locators like: id=PLACEHOLDER_ELEMENT, css=PLACEHOLDER_SELECTOR
"""
        
        messages = [{"role": "user", "content": browser_keywords_prompt}]
        ai_response = get_ai_response(messages, 8192)
        
        browser_keywords_content = extract_robot_code(ai_response)
        if browser_keywords_content:
            resources.append({
                "id": str(uuid.uuid4()),
                "filename": "BrowserKeywords.resource",
                "content": browser_keywords_content,
                "file_type": "resource",
                "created_at": datetime.now().isoformat(),
            })
        
        # Generate UIElements.resource
        ui_elements_prompt = f"""
Generate a Robot Framework resource file called UIElements.resource with UI element locators.

Based on these test cases, create placeholder locators for common UI elements:
{json.dumps([tc.get('test_steps', []) for tc in test_cases[:5]], indent=2)}

Create a resource file with variables for UI locators:
```robot
*** Variables ***
# Login Page Elements
${{LOGIN_USERNAME_FIELD}}    id=PLACEHOLDER_USERNAME
${{LOGIN_PASSWORD_FIELD}}    id=PLACEHOLDER_PASSWORD
${{LOGIN_SUBMIT_BUTTON}}     id=PLACEHOLDER_LOGIN_BUTTON

# Navigation Elements
${{MAIN_MENU}}              css=PLACEHOLDER_MAIN_MENU
${{LOGOUT_BUTTON}}          css=PLACEHOLDER_LOGOUT

# Common Elements
${{LOADING_SPINNER}}        css=PLACEHOLDER_LOADING
${{ERROR_MESSAGE}}          css=PLACEHOLDER_ERROR
${{SUCCESS_MESSAGE}}        css=PLACEHOLDER_SUCCESS

# Add more elements based on the test cases
```

Include comments explaining where engineers should update the placeholder values.
"""
        
        messages = [{"role": "user", "content": ui_elements_prompt}]
        ai_response = get_ai_response(messages, 4096)
        
        ui_elements_content = extract_robot_code(ai_response)
        if ui_elements_content:
            resources.append({
                "id": str(uuid.uuid4()),
                "filename": "UIElements.resource",
                "content": ui_elements_content,
                "file_type": "resource",
                "created_at": datetime.now().isoformat(),
            })
            
    except Exception as e:
        app.logger.error(f"Error generating Robot resources: {e}")
        # Add fallback resource files
        resources.extend(generate_fallback_robot_resources())
    
    return resources

def extract_robot_code(ai_response):
    """Extract Robot Framework code from AI response"""
    if not ai_response:
        return None
    
    # Look for code blocks
    import re
    
    # Try to find robot code block
    robot_match = re.search(r'```robot\n(.*?)\n```', ai_response, re.DOTALL)
    if robot_match:
        return robot_match.group(1).strip()
    
    # Try to find generic code block
    code_match = re.search(r'```\n(.*?)\n```', ai_response, re.DOTALL)
    if code_match:
        content = code_match.group(1).strip()
        if '*** Settings ***' in content or '*** Test Cases ***' in content:
            return content
    
    # If no code blocks, check if the entire response looks like Robot Framework
    if '*** Settings ***' in ai_response or '*** Test Cases ***' in ai_response:
        return ai_response.strip()
    
    return None

def generate_fallback_robot_script(test_cases, test_type):
    """Generate a basic Robot Framework script as fallback"""
    script_content = f"""*** Settings ***
Library    Browser
Resource    ../resources/BrowserKeywords.resource
Resource    ../resources/UIElements.resource

*** Variables ***
${{BASE_URL}}    http://localhost:3000
${{TIMEOUT}}    10s

*** Test Cases ***"""
    
    for test_case in test_cases:
        script_content += f"""
{test_case['title']}
    [Documentation]    {test_case['description']}
    [Tags]    {test_case['test_type']}    {test_case['priority'].lower()}
    Setup Browser Session
    Navigate To Application"""
        
        for step in test_case.get("test_steps", []):
            script_content += f"""
    # Step {step['step_no']}: {step['action']}
    # Expected: {step['expected']}
    Log    Executing: {step['action']}"""
        
        script_content += f"""
    # Verify: {test_case['expected_result']}
    Log    Test completed successfully
    [Teardown]    Close Browser Session
"""
    
    script_content += """
*** Keywords ***
Setup Browser Session
    New Browser    chromium    headless=False
    New Page    ${BASE_URL}
    Wait For Load State    networkidle

Navigate To Application
    Go To    ${BASE_URL}
    Wait For Load State    networkidle

Close Browser Session
    Close Browser
"""
    
    return {
        "id": str(uuid.uuid4()),
        "filename": f"{test_type.title()}Tests.robot",
        "content": script_content,
        "test_type": test_type,
        "file_type": "test_suite",
        "created_at": datetime.now().isoformat(),
    }

def generate_fallback_robot_resources():
    """Generate basic resource files as fallback"""
    browser_keywords = """*** Settings ***
Library    Browser
Library    Collections

*** Variables ***
${DEFAULT_TIMEOUT}    10s

*** Keywords ***
Setup Browser Session
    New Browser    chromium    headless=False
    Set Browser Timeout    ${DEFAULT_TIMEOUT}

Navigate To Page
    [Arguments]    ${url}
    New Page    ${url}
    Wait For Load State    networkidle

Click Element By Locator
    [Arguments]    ${locator}
    Click    ${locator}
    Wait For Load State    networkidle

Input Text To Field
    [Arguments]    ${locator}    ${text}
    Fill Text    ${locator}    ${text}

Verify Element Text
    [Arguments]    ${locator}    ${expected_text}
    ${actual_text}=    Get Text    ${locator}
    Should Be Equal    ${actual_text}    ${expected_text}
"""
    
    ui_elements = """*** Variables ***
# Login Page Elements - UPDATE THESE PLACEHOLDERS
${LOGIN_USERNAME_FIELD}    id=PLACEHOLDER_USERNAME
${LOGIN_PASSWORD_FIELD}    id=PLACEHOLDER_PASSWORD
${LOGIN_SUBMIT_BUTTON}     id=PLACEHOLDER_LOGIN_BUTTON

# Navigation Elements - UPDATE THESE PLACEHOLDERS
${MAIN_MENU}              css=PLACEHOLDER_MAIN_MENU
${LOGOUT_BUTTON}          css=PLACEHOLDER_LOGOUT

# Common Elements - UPDATE THESE PLACEHOLDERS
${LOADING_SPINNER}        css=PLACEHOLDER_LOADING
${ERROR_MESSAGE}          css=PLACEHOLDER_ERROR
${SUCCESS_MESSAGE}        css=PLACEHOLDER_SUCCESS

# TODO: Update all PLACEHOLDER values with actual locators from your application
"""
    
    return [
        {
            "id": str(uuid.uuid4()),
            "filename": "BrowserKeywords.resource",
            "content": browser_keywords,
            "file_type": "resource",
            "created_at": datetime.now().isoformat(),
        },
        {
            "id": str(uuid.uuid4()),
            "filename": "UIElements.resource", 
            "content": ui_elements,
            "file_type": "resource",
            "created_at": datetime.now().isoformat(),
        }
    ]

def generate_mock_robot_scripts(test_cases):
    """Generate mock Robot Framework scripts when AI is not available"""
    scripts = []
    
    # Add mock resource files
    scripts.extend(generate_fallback_robot_resources())
    
    # Add mock test files
    for test_case in test_cases[:2]:  # Limit to 2 for mock
        script = generate_fallback_robot_script([test_case], test_case.get('test_type', 'general'))
        scripts.append(script)
    
    return scripts

def generate_mock_robot_resources():
    """Generate mock resource files when AI is not available"""
    return generate_fallback_robot_resources()

def generate_traceability_matrix(scenarios, test_cases):
    """Generate traceability matrix between scenarios and test cases"""
    matrix = []
    for scenario in scenarios:
        related_cases = [tc for tc in test_cases if tc["scenario_id"] == scenario["id"]]
        matrix_entry = {
            "scenario_id": scenario["id"],
            "scenario_title": scenario["title"],
            "test_type": scenario["test_type"],
            "priority": scenario["priority"],
            "test_cases": [{
                "id": tc["id"],
                "title": tc["title"],
                "priority": tc["priority"]
            } for tc in related_cases],
            "coverage": len(related_cases),
        }
        matrix.append(matrix_entry)
    return matrix
# Authentication Routes
@app.route("/")
def root():
    """Root route - redirect to launch or dashboard based on auth status"""
    if 'user' in session:
        return redirect(url_for('index'))
    return redirect(url_for('launch_page'))

@app.route("/launch")
def launch_page():
    """Launch/Login page"""
    if 'user' in session:
        return redirect(url_for('index'))
    return render_template("launch.html")

@app.route("/login", methods=["POST"])
def login():
    """Handle user login"""
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    
    if not email or not password:
        flash('Please provide both email and password', 'error')
        return redirect(url_for('launch_page'))
    
    user = authenticate_user(email, password)
    if user:
        # Store user info in session
        session['user'] = {
            'email': email,
            'name': user['name'],
            'role': user['role'],
            'company': user['company'],
            'login_time': datetime.now().isoformat()
        }
        session.permanent = True
        
        app.logger.info(f"User {email} logged in successfully")
        flash(f'Welcome back, {user["name"]}!', 'success')
        return redirect(url_for('index'))
    else:
        app.logger.warning(f"Failed login attempt for {email}")
        flash('Invalid email or password. Please try again.', 'error')
        return redirect(url_for('launch_page'))

@app.route("/dashboard")
@login_required
def dashboard():
    """Dashboard page - redirect to index"""
    return redirect(url_for('index'))

@app.route("/integrations")
@login_required
def integrations():
    """Integrations page for Jira, BrowserStack, etc."""
    return render_template("integrations.html")

@app.route("/logout")
def logout():
    """Handle user logout"""
    user_email = session.get('user', {}).get('email', 'Unknown')
    
    # Store session stats for logout page
    session_stats = {
        'scenarios': len(get_session_data().get('scenarios', [])),
        'test_cases': len(get_session_data().get('test_cases', [])),
        'scripts': len(get_session_data().get('scripts', []))
    }
    
    # Clear session
    session.clear()
    
    app.logger.info(f"User {user_email} logged out")
    return render_template("logout.html", session_stats=session_stats)

@app.route("/test-jira-connection", methods=["POST"])
def test_jira_connection():
    """Test Jira connection without saving configuration"""
    if 'user' not in session:
        return jsonify({"success": False, "message": "Not authenticated"}), 401
    
    try:
        config = request.get_json()
        
        # Validate required fields
        required_fields = ['base_url', 'username', 'api_token', 'project_key']
        for field in required_fields:
            if not config.get(field):
                return jsonify({"success": False, "message": f"Missing required field: {field}"}), 400
        
        # Test connection
        jira_client = JiraClient(
            config['base_url'],
            config['username'],
            config['api_token']
        )
        
        # Try to get project info to test connection
        if jira_client.test_connection(config['project_key']):
            return jsonify({"success": True, "message": "Connection successful"})
        else:
            return jsonify({"success": False, "message": "Failed to connect to Jira"})
            
    except Exception as e:
        app.logger.error(f"Error testing Jira connection: {str(e)}")
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/integration-stats")
def integration_stats():
    """Get integration statistics"""
    if 'user' not in session:
        return jsonify({"success": False, "message": "Not authenticated"}), 401
    
    # Get stats from session or database
    stats = session.get('integration_stats', {
        'total': 0,
        'successful': 0,
        'failed': 0
    })
    
    return jsonify(stats)

@app.route("/index")
@login_required
def index():
    """Main dashboard - User Story input (requires authentication)"""
    user = get_current_user()
    # Azure OpenAI info for display
    azure_info = {
        "endpoint": AZURE_OPENAI_ENDPOINT,
        "model": AZURE_OPENAI_MODEL,
        "deployment": AZURE_OPENAI_DEPLOYMENT,
        "status": "connected" if client else "disconnected"
    }
    return render_template("index.html", test_types=TEST_TYPES, user=user, azure_info=azure_info)

# Scenario Management Routes
@app.route("/generate-scenarios", methods=["POST"])
@login_required
def generate_scenarios():
    """Generate test scenarios from user story"""
    try:
        data = request.json if request.json is not None else {}
        if not data.get("user_story") or not data.get("acceptance_criteria"):
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "Missing Required Information",
                    "message": ("Please provide both user story and acceptance criteria "
                               "to generate test scenarios."),
                    "field_errors": {
                        "user_story": ("User story is required" if
                                       not data.get("user_story") else None),
                        "acceptance_criteria":
                        ("Acceptance criteria is required"
                         if not data.get("acceptance_criteria") else None),
                    },
                }),
                400,
            )

        if not data.get("test_types"):
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Test Types Selected",
                    "message": "Please select at least one test type to generate scenarios.",
                    "field_errors": {
                        "test_types": "At least one test type must be selected"
                    },
                }),
                400,
            )

        update_session_data("user_story", data.get("user_story", ""))
        update_session_data("acceptance_criteria", data.get("acceptance_criteria", ""))
        update_session_data("test_types", data.get("test_types", []))
        update_session_data("testing_culture", data.get("testing_culture", "traditional"))
        session_data = get_session_data()

        if "all" in session_data["test_types"]:
            update_session_data("test_types", [
                "unit", "system", "e2e", "performance", "accessibility", "crossbrowser"
            ])
            session_data = get_session_data()

        scenarios = generate_ai_scenarios(
            session_data["user_story"],
            session_data["acceptance_criteria"],
            session_data["test_types"],
            session_data.get("testing_culture", "traditional")
        )

        if not scenarios:
            return (
                jsonify({
                    "success": False,
                    "error": "generation_failed",
                    "title": "Scenario Generation Failed",
                    "message": ("Unable to generate test scenarios. This might be due to AI service "
                               "issues. Please try again."),
                    "fallback_action": "Try again",
                }),
                500,
            )

        update_session_data("scenarios", scenarios)
        os.makedirs("generated/scenarios", exist_ok=True)
        scenario_file = f"generated/scenarios/scenarios_{session_data['session_id']}.json"
        with open(scenario_file, "w") as f:
            json.dump(scenarios, f, indent=2)

        # Get current provider for success message
        current_provider = session.get("ai_provider", "azure")
        provider_name = "Azure OpenAI" if current_provider == "azure" else f"OpenRouter ({session.get('openrouter_model', 'Unknown Model')})"
        
        return jsonify({
            "success": True,
            "scenarios": scenarios,
            "session_id": session_data["session_id"],
            "message": f"Successfully generated {len(scenarios)} test scenarios using {provider_name}!",
        })
    except Exception as e:
        app.logger.error(f"Error in generate_scenarios: {e}")
        return (
            jsonify({
                "success": False,
                "error": "server_error",
                "title": "Server Error",
                "message": "An unexpected error occurred while generating test scenarios. Please try again.",
                "details": str(e) if app.debug else None,
            }),
            500,
        )

@app.route("/update-scenarios", methods=["POST"])
@login_required
def update_scenarios():
    """Update edited scenarios"""
    try:
        data = request.json if request.json is not None else {}
        scenarios = data.get("scenarios", [])
        if not scenarios:
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Scenarios to Update",
                    "message": "Please provide scenarios to update.",
                }),
                400,
            )

        update_session_data("scenarios", scenarios)
        session_data = get_session_data()
        os.makedirs("generated/scenarios", exist_ok=True)
        scenario_file = f"generated/scenarios/scenarios_{session_data['session_id']}.json"
        with open(scenario_file, "w") as f:
            json.dump(session_data["scenarios"], f, indent=2)

        return jsonify({
            "success": True,
            "message": "Scenarios updated successfully!"
        })
    except Exception as e:
        app.logger.error(f"Error in update_scenarios: {e}")
        return (
            jsonify({
                "success": False,
                "error": "server_error",
                "title": "Update Failed",
                "message": "An error occurred while updating scenarios. Please try again.",
                "details": str(e) if app.debug else None,
            }),
            500,
        )

@app.route("/delete-scenarios", methods=["POST"])
@login_required
def delete_scenarios():
    """Delete selected scenarios"""
    try:
        data = request.json if request.json is not None else {}
        scenario_ids = data.get("scenario_ids", [])
        if not scenario_ids:
            return jsonify({
                "success": False,
                "error": "validation_error",
                "title": "No Scenarios Selected",
                "message": "Please select scenarios to delete.",
            }), 400

        session_data = get_session_data()
        original_count = len(session_data.get("scenarios", []))
        
        # Filter out scenarios with matching IDs
        updated_scenarios = [
            scenario for scenario in session_data.get("scenarios", [])
            if scenario.get("id") not in scenario_ids
        ]
        
        update_session_data("scenarios", updated_scenarios)
        deleted_count = original_count - len(updated_scenarios)
        
        # Update file
        scenario_file = f"generated/scenarios/scenarios_{session_data['session_id']}.json"
        with open(scenario_file, "w") as f:
            json.dump(updated_scenarios, f, indent=2)

        return jsonify({
            "success": True,
            "message": f"Successfully deleted {deleted_count} scenario(s)!",
            "scenarios": updated_scenarios
        })
    except Exception as e:
        app.logger.error(f"Error in delete_scenarios: {e}")
        return jsonify({
            "success": False,
            "error": "server_error",
            "title": "Delete Failed",
            "message": "An error occurred while deleting scenarios. Please try again.",
            "details": str(e) if app.debug else None,
        }), 500

# Test Case Management Routes
@app.route("/generate-testcases", methods=["POST"])
@login_required
def generate_testcases():
    """Generate test cases from scenarios"""
    try:
        session_data = get_session_data()
        scenarios = session_data.get("scenarios", [])
        if not scenarios:
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Scenarios Available",
                    "message": ("Please generate test scenarios first before creating test cases."),
                    "redirect": "/scenarios",
                }),
                400,
            )

        testing_culture = session_data.get("testing_culture", "traditional")
        test_cases = generate_test_cases_from_scenarios(scenarios, testing_culture)
        if not test_cases:
            return (
                jsonify({
                    "success": False,
                    "error": "generation_failed",
                    "title": "Test Case Generation Failed",
                    "message": ("Unable to generate test cases from scenarios. Please try again."),
                    "fallback_action": "Try again",
                }),
                500,
            )

        update_session_data("test_cases", test_cases)
        os.makedirs("generated/testcases", exist_ok=True)
        testcase_file = f"generated/testcases/testcases_{session_data['session_id']}.json"
        with open(testcase_file, "w") as f:
            json.dump(test_cases, f, indent=2)

        # Get current provider for success message
        current_provider = session.get("ai_provider", "azure")
        provider_name = "Azure OpenAI" if current_provider == "azure" else f"OpenRouter ({session.get('openrouter_model', 'Unknown Model')})"
        
        return jsonify({
            "success": True,
            "test_cases": test_cases,
            "session_id": session_data["session_id"],
            "message": f"Successfully generated {len(test_cases)} detailed test cases using {provider_name}!",
        })
    except Exception as e:
        app.logger.error(f"Error in generate_testcases: {e}")
        return (
            jsonify({
                "success": False,
                "error": "server_error",
                "title": "Server Error",
                "message": "An unexpected error occurred while generating test cases. Please try again.",
                "details": str(e) if app.debug else None,
            }),
            500,
        )

@app.route("/update-testcases", methods=["POST"])
@login_required
def update_testcases():
    """Update edited test cases"""
    try:
        data = request.json if request.json is not None else {}
        test_cases = data.get("test_cases", [])
        if not test_cases:
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Test Cases to Update",
                    "message": "Please provide test cases to update.",
                }),
                400,
            )

        update_session_data("test_cases", test_cases)
        session_data = get_session_data()
        os.makedirs("generated/testcases", exist_ok=True)
        testcase_file = f"generated/testcases/testcases_{session_data['session_id']}.json"
        with open(testcase_file, "w") as f:
            json.dump(session_data["test_cases"], f, indent=2)

        return jsonify({
            "success": True,
            "message": "Test cases updated successfully!"
        })
    except Exception as e:
        app.logger.error(f"Error in update_testcases: {e}")
        return (
            jsonify({
                "success": False,
                "error": "server_error",
                "title": "Update Failed",
                "message": "An error occurred while updating test cases. Please try again.",
                "details": str(e) if app.debug else None,
            }),
            500,
        )

@app.route("/delete-testcases", methods=["POST"])
@login_required
def delete_testcases():
    """Delete selected test cases"""
    try:
        data = request.json if request.json is not None else {}
        testcase_ids = data.get("testcase_ids", [])
        if not testcase_ids:
            return jsonify({
                "success": False,
                "error": "validation_error",
                "title": "No Test Cases Selected",
                "message": "Please select test cases to delete.",
            }), 400

        session_data = get_session_data()
        original_count = len(session_data.get("test_cases", []))
        
        # Filter out test cases with matching IDs
        updated_test_cases = [
            test_case for test_case in session_data.get("test_cases", [])
            if test_case.get("id") not in testcase_ids
        ]
        
        update_session_data("test_cases", updated_test_cases)
        deleted_count = original_count - len(updated_test_cases)
        
        # Update file
        testcase_file = f"generated/testcases/testcases_{session_data['session_id']}.json"
        with open(testcase_file, "w") as f:
            json.dump(updated_test_cases, f, indent=2)

        return jsonify({
            "success": True,
            "message": f"Successfully deleted {deleted_count} test case(s)!",
            "test_cases": updated_test_cases
        })
    except Exception as e:
        app.logger.error(f"Error in delete_testcases: {e}")
        return jsonify({
            "success": False,
            "error": "server_error",
            "title": "Delete Failed",
            "message": "An error occurred while deleting test cases. Please try again.",
            "details": str(e) if app.debug else None,
        }), 500

# Page Routes
@app.route("/scenarios")
@login_required
def scenarios_page():
    """Test Scenarios page"""
    return render_template("scenarios.html", test_types=TEST_TYPES)

@app.route("/testcases")
@login_required
def testcases_page():
    """Test Cases page"""
    return render_template("testcases.html")

@app.route("/session-data")
@login_required
def session_data():
    """Get current session data"""
    session_data = get_session_data()
    return jsonify({
        "success": True,
        "scenarios": session_data.get("scenarios", []),
        "test_cases": session_data.get("test_cases", []),
        "scripts": session_data.get("scripts", []),
        "session_id": session_data.get("session_id", ""),
        "testing_culture": session_data.get("testing_culture", "traditional"),
    })

# Additional Routes from Original Application

@app.route("/automation")
@login_required
def automation_page():
    """Robot Framework Automation page"""
    return render_template("automation.html")

@app.route("/results")
@login_required
def results_page():
    """Results and Downloads page"""
    return render_template("results.html")

@app.route("/generate-automation", methods=["POST"])
@login_required
def generate_automation():
    """Generate Robot Framework automation scripts"""
    try:
        session_data = get_session_data()
        test_cases = session_data.get("test_cases", [])
        if not test_cases:
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Test Cases Available",
                    "message": ("Please generate test cases first before creating automation scripts."),
                    "redirect": "/testcases",
                }),
                400,
            )

        testing_culture = session_data.get("testing_culture", "traditional")
        scripts = generate_robot_scripts(test_cases, testing_culture)
        if not scripts:
            return (
                jsonify({
                    "success": False,
                    "error": "generation_failed",
                    "title": "Automation Generation Failed",
                    "message": ("Unable to generate automation scripts. Please try again."),
                    "fallback_action": "Try again",
                }),
                500,
            )

        update_session_data("scripts", scripts)
        
        # Create proper Robot Framework directory structure
        os.makedirs("generated/robot/tests", exist_ok=True)
        os.makedirs("generated/robot/resources", exist_ok=True)
        
        for script in scripts:
            if script.get("file_type") == "resource":
                script_file = f"generated/robot/resources/{script['filename']}"
            else:
                script_file = f"generated/robot/tests/{script['filename']}"
            
            with open(script_file, "w", encoding="utf-8") as f:
                f.write(script["content"])

        # Get current provider for success message
        current_provider = session.get("ai_provider", "azure")
        provider_name = "Azure OpenAI" if current_provider == "azure" else f"OpenRouter ({session.get('openrouter_model', 'Unknown Model')})"
        
        return jsonify({
            "success": True,
            "scripts": scripts,
            "message": f"Successfully generated {len(scripts)} automation scripts using {provider_name}!",
        })
    except Exception as e:
        app.logger.error(f"Error in generate_automation: {e}")
        return (
            jsonify({
                "success": False,
                "error": "server_error",
                "title": "Server Error",
                "message": ("An unexpected error occurred while generating automation scripts. "
                           "Please try again."),
                "details": str(e) if app.debug else None,
            }),
            500,
        )

@app.route("/generate-traceability")
@login_required
def generate_traceability():
    """Generate and display traceability matrix"""
    try:
        session_data = get_session_data()
        scenarios = session_data.get("scenarios", [])
        test_cases = session_data.get("test_cases", [])

        if not scenarios:
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Scenarios Available",
                    "message": ("Please generate test scenarios first before creating traceability matrix."),
                    "redirect": "/scenarios",
                }),
                400,
            )

        if not test_cases:
            return (
                jsonify({
                    "success": False,
                    "error": "validation_error",
                    "title": "No Test Cases Available",
                    "message": ("Please generate test cases first before creating traceability matrix."),
                    "redirect": "/testcases",
                }),
                400,
            )

        matrix = generate_traceability_matrix(scenarios, test_cases)
        if not matrix:
            return (
                jsonify({
                    "success": False,
                    "error": "generation_failed",
                    "title": "Traceability Generation Failed",
                    "message": ("Unable to generate traceability matrix. Please ensure you have valid "
                               "scenarios and test cases."),
                }),
                500,
            )

        os.makedirs("generated/reports", exist_ok=True)
        matrix_file = f"generated/reports/traceability_{session_data['session_id']}.json"
        with open(matrix_file, "w") as f:
            json.dump(matrix, f, indent=2)

        return jsonify({
            "success": True,
            "traceability_matrix": matrix,
            "message": "Traceability matrix generated successfully!",
        })
    except Exception as e:
        app.logger.error(f"Error in generate_traceability: {e}")
        return (
            jsonify({
                "success": False,
                "error": "server_error",
                "title": "Server Error",
                "message": ("An unexpected error occurred while generating traceability matrix. "
                           "Please try again."),
                "details": str(e) if app.debug else None,
            }),
            500,
        )

@app.route("/download-all")
@login_required
def download_all():
    """Download all generated artifacts as ZIP"""
    session_data = get_session_data()
    if not (session_data.get("scenarios") or session_data.get("test_cases") or session_data.get("scripts")):
        return (
            jsonify({
                "success": False,
                "error": "no_content",
                "title": "No Content Available",
                "message": ("There is no generated content to download. "
                           "Please complete the test generation workflow first."),
                "action": "Start Test Generation",
            }),
            404,
        )

    try:
        temp_dir = tempfile.mkdtemp()
        zip_path = os.path.join(temp_dir, f"TestWeaver_AI_{session_data['session_id']}.zip")
        with zipfile.ZipFile(zip_path, "w") as zipf:
            scenario_file = f"generated/scenarios/scenarios_{session_data['session_id']}.json"
            if os.path.exists(scenario_file):
                zipf.write(scenario_file, "scenarios.json")

            testcase_file = f"generated/testcases/testcases_{session_data['session_id']}.json"
            if os.path.exists(testcase_file):
                zipf.write(testcase_file, "test_cases.json")

            matrix_file = f"generated/reports/traceability_{session_data['session_id']}.json"
            if os.path.exists(matrix_file):
                zipf.write(matrix_file, "traceability_matrix.json")

            # Add Robot Framework scripts to ZIP
            for script in session_data.get("scripts", []):
                if script.get("file_type") == "resource":
                    script_file = f"generated/robot/resources/{script['filename']}"
                    zip_path_in_archive = f"robot_framework/resources/{script['filename']}"
                else:
                    script_file = f"generated/robot/tests/{script['filename']}"
                    zip_path_in_archive = f"robot_framework/tests/{script['filename']}"
                
                if os.path.exists(script_file):
                    zipf.write(script_file, zip_path_in_archive)

            readme_content = f"""# TestWeaver.AI Generated Test Artifacts

Generated on: {datetime.now().isoformat()}
Session ID: {session_data['session_id']}

## User Story
{session_data.get('user_story', 'N/A')}

## Acceptance Criteria
{session_data.get('acceptance_criteria', 'N/A')}

## Test Types
{', '.join([TEST_TYPES[t] for t in session_data.get('test_types', [])])}

## Files Included
- scenarios.json: Generated test scenarios
- test_cases.json: Detailed test cases
- traceability_matrix.json: Scenario-to-test-case mapping
- robot_framework/: Complete Robot Framework test suite
  - tests/: Test suite files (.robot)
  - resources/: Shared keywords and UI locators (.resource)

## Running Robot Framework Tests
1. Install dependencies:
   ```
   pip install robotframework robotframework-browser
   rfbrowser init
   ```

2. Update UI locators:
   - Edit robot_framework/resources/UIElements.resource
   - Replace all PLACEHOLDER values with actual element locators

3. Run tests:
   ```
   robot robot_framework/tests/          # Run all tests
   robot robot_framework/tests/LoginTests.robot  # Run specific suite
   ```

## Testing Culture
Testing Culture: {session_data.get('testing_culture', 'traditional').upper()}
- Traditional: Standard test case format with procedural steps
- BDD: Given-When-Then format for behavior-driven development
"""
            zipf.writestr("README.md", readme_content)

        return send_file(
            zip_path,
            as_attachment=True,
            download_name=f"TestWeaver_AI_{session_data['session_id']}.zip",
        )
    except Exception as e:
        return (
            jsonify({
                "success": False,
                "error": "download_failed",
                "title": "Download Failed",
                "message": "An error occurred while creating the download package. Please try again.",
                "details": str(e),
            }),
            500,
        )

@app.route("/download-scenarios")
@login_required
def download_scenarios():
    """Download scenarios as JSON"""
    session_data = get_session_data()
    if not session_data.get("scenarios"):
        return (
            jsonify({
                "success": False,
                "error": "no_scenarios",
                "title": "No Test Scenarios Available",
                "message": ("You need to generate test scenarios first before downloading. "
                           "Please go to the Test Scenarios page and create some scenarios."),
                "action": "Go to Test Scenarios",
            }),
            404,
        )

    try:
        response = make_response(json.dumps(session_data["scenarios"], indent=2))
        response.headers["Content-Type"] = "application/json"
        response.headers["Content-Disposition"] = (
            f"attachment; filename=scenarios_{session_data['session_id']}.json"
        )
        return response
    except Exception as e:
        return (
            jsonify({
                "success": False,
                "error": "download_failed",
                "title": "Download Failed",
                "message": "An error occurred while preparing the download. Please try again.",
                "details": str(e),
            }),
            500,
        )

@app.route("/download-testcases")
@login_required
def download_testcases():
    """Download test cases as JSON"""
    session_data = get_session_data()
    if not session_data.get("test_cases"):
        return (
            jsonify({
                "success": False,
                "error": "no_testcases",
                "title": "No Test Cases Available",
                "message": ("You need to generate test cases first before downloading. "
                           "Please generate test scenarios and then create test cases from them."),
                "action": "Go to Test Cases",
            }),
            404,
        )

    try:
        response = make_response(json.dumps(session_data["test_cases"], indent=2))
        response.headers["Content-Type"] = "application/json"
        response.headers["Content-Disposition"] = (
            f"attachment; filename=test_cases_{session_data['session_id']}.json"
        )
        return response
    except Exception as e:
        return (
            jsonify({
                "success": False,
                "error": "download_failed",
                "title": "Download Failed",
                "message": "An error occurred while preparing the download. Please try again.",
                "details": str(e),
            }),
            500,
        )

@app.route("/download-scripts")
@login_required
def download_scripts():
    """Download Robot Framework scripts as ZIP"""
    session_data = get_session_data()
    if not session_data.get("scripts"):
        return (
            jsonify({
                "success": False,
                "error": "no_scripts",
                "title": "No Robot Scripts Available",
                "message": ("You need to generate Robot Framework scripts first before downloading. "
                           "Please complete the full workflow: Scenarios → Test Cases → Robot Scripts."),
                "action": "Go to Robot Scripts",
            }),
            404,
        )

    try:
        zip_path = f"generated/downloads/robot_scripts_{session_data['session_id']}.zip"
        os.makedirs(os.path.dirname(zip_path), exist_ok=True)
        with zipfile.ZipFile(zip_path, "w") as zipf:
            for script in session_data["scripts"]:
                zipf.writestr(script["filename"], script["content"])
        return send_file(
            zip_path,
            as_attachment=True,
            download_name=f"robot_scripts_{session_data['session_id']}.zip",
        )
    except Exception as e:
        return (
            jsonify({
                "success": False,
                "error": "download_failed",
                "title": "Download Failed",
                "message": "An error occurred while preparing the download. Please try again.",
                "details": str(e),
            }),
            500,
        )

@app.route("/reset")
@login_required
def reset_session():
    """Reset current session"""
    session.clear()
    init_session()
    return redirect(url_for("index"))

@app.route("/health")
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "TestWeaver.AI",
        "timestamp": datetime.now().isoformat()
    })

@app.route("/test-mobile")
def test_mobile():
    """Test mobile navigation page"""
    return send_file("test_mobile.html")

@app.route("/create-test-data", methods=["POST"])
@login_required
def create_test_data():
    """Create sample test data for debugging"""
    try:
        # Sample scenarios
        sample_scenarios = [
            {
                "id": str(uuid.uuid4()),
                "title": "Facebook Login Test",
                "description": "Test login functionality on Facebook",
                "priority": "High",
                "test_type": "Functional",
                "preconditions": "User has valid Facebook account credentials",
                "expected_result": "User successfully logs into Facebook application",
                "steps": [
                    "Navigate to Facebook login page",
                    "Enter valid username and password",
                    "Click on login button",
                    "Verify user is redirected to Facebook home page"
                ],
                "created_at": datetime.now().isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Facebook Logout Test",
                "description": "Test logout functionality on Facebook",
                "priority": "Medium",
                "test_type": "Functional",
                "preconditions": "User is already logged into Facebook",
                "expected_result": "User successfully logs out of Facebook application",
                "steps": [
                    "Click on user profile menu",
                    "Select logout option",
                    "Confirm logout action",
                    "Verify user is redirected to login page"
                ],
                "created_at": datetime.now().isoformat()
            }
        ]
        
        # Sample test cases
        sample_test_cases = [
            {
                "id": str(uuid.uuid4()),
                "title": "TC001 - Valid Login Test",
                "description": "Verify user can login with valid credentials",
                "priority": "High",
                "test_type": "Functional",
                "preconditions": "User has valid Facebook account",
                "test_data": "username: test@example.com, password: Test123!",
                "expected_result": "User successfully logs into Facebook",
                "test_steps": [
                    {
                        "step_no": 1,
                        "action": "Navigate to Facebook login page",
                        "expected": "Login page is displayed"
                    },
                    {
                        "step_no": 2,
                        "action": "Enter valid username and password",
                        "expected": "Credentials are entered correctly"
                    },
                    {
                        "step_no": 3,
                        "action": "Click login button",
                        "expected": "User is redirected to Facebook home page"
                    }
                ],
                "created_at": datetime.now().isoformat()
            }
        ]
        
        # Update session data
        update_session_data("scenarios", sample_scenarios)
        update_session_data("test_cases", sample_test_cases)
        
        return jsonify({
            "success": True,
            "message": "Test data created successfully",
            "scenarios_count": len(sample_scenarios),
            "test_cases_count": len(sample_test_cases)
        })
        
    except Exception as e:
        app.logger.error(f"Error creating test data: {e}")
        return jsonify({
            "success": False,
            "error": "server_error",
            "message": "Failed to create test data"
        }), 500

# Jira Integration Functions
class JiraClient:
    """Jira API client for creating issues and managing integration"""
    
    def __init__(self, base_url, username, api_token):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.api_token = api_token
        self.session = requests.Session()
        
        # Set up authentication
        auth_string = f"{username}:{api_token}"
        auth_bytes = auth_string.encode('ascii')
        auth_b64 = base64.b64encode(auth_bytes).decode('ascii')
        self.session.headers.update({
            'Authorization': f'Basic {auth_b64}',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def test_connection(self):
        """Test Jira connection and get server info"""
        try:
            response = self.session.get(f"{self.base_url}/rest/api/2/serverInfo")
            if response.status_code == 200:
                return {"success": True, "data": response.json()}
            else:
                return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def create_issue(self, project_key, issue_type, summary, description, labels=None, priority=None):
        """Create a Jira issue"""
        try:
            issue_data = {
                "fields": {
                    "project": {"key": project_key},
                    "summary": summary,
                    "description": description,
                    "issuetype": {"name": issue_type}
                }
            }
            
            # Add optional fields
            if labels:
                issue_data["fields"]["labels"] = labels
            
            if priority:
                issue_data["fields"]["priority"] = {"name": priority}
            
            response = self.session.post(
                f"{self.base_url}/rest/api/2/issue",
                json=issue_data
            )
            
            if response.status_code == 201:
                return {"success": True, "issue": response.json()}
            else:
                return {"success": False, "error": f"HTTP {response.status_code}: {response.text}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

def get_jira_config():
    """Get Jira configuration from session"""
    session_data = get_session_data()
    return session_data.get("jira_config", {})

def save_jira_config(config):
    """Save Jira configuration to session"""
    update_session_data("jira_config", config)

def format_scenario_for_jira(scenario, testing_culture="traditional"):
    """Format test scenario for Jira issue description"""
    if testing_culture == "bdd":
        description = f"""*User Story Format:*
{scenario.get('description', 'N/A')}

*Test Type:* {scenario.get('test_type', 'N/A')}
*Priority:* {scenario.get('priority', 'Medium')}

*Preconditions:*
{scenario.get('preconditions', 'N/A')}

*Test Steps:*
{chr(10).join([f"{i+1}. {step}" for i, step in enumerate(scenario.get('test_steps', []))])}

*Expected Result:*
{scenario.get('expected_result', 'N/A')}

*Generated by:* TestWeaver.AI
*Testing Culture:* BDD (Behavior-Driven Development)
"""
    else:
        description = f"""*Description:*
{scenario.get('description', 'N/A')}

*Test Type:* {scenario.get('test_type', 'N/A')}
*Priority:* {scenario.get('priority', 'Medium')}

*Preconditions:*
{scenario.get('preconditions', 'N/A')}

*Test Steps:*
{chr(10).join([f"{i+1}. {step}" for i, step in enumerate(scenario.get('test_steps', []))])}

*Expected Result:*
{scenario.get('expected_result', 'N/A')}

*Generated by:* TestWeaver.AI
*Testing Culture:* Traditional
"""
    return description

# Jira Integration Routes
@app.route("/jira-config", methods=["GET", "POST"])
@login_required
def jira_config():
    """Jira configuration endpoint"""
    if request.method == "GET":
        config = get_jira_config()
        # Don't return sensitive data
        safe_config = {
            "base_url": config.get("base_url", ""),
            "username": config.get("username", ""),
            "project_key": config.get("project_key", ""),
            "issue_type": config.get("issue_type", "Task"),
            "configured": bool(config.get("api_token"))
        }
        return jsonify({"success": True, "config": safe_config})
    
    elif request.method == "POST":
        try:
            data = request.get_json()
            
            # Validate required fields
            required_fields = ["base_url", "username", "api_token", "project_key"]
            for field in required_fields:
                if not data.get(field):
                    return jsonify({
                        "success": False,
                        "error": "validation_error",
                        "message": f"Missing required field: {field}"
                    }), 400
            
            # Test Jira connection
            jira_client = JiraClient(
                data["base_url"],
                data["username"], 
                data["api_token"]
            )
            
            connection_test = jira_client.test_connection()
            if not connection_test["success"]:
                return jsonify({
                    "success": False,
                    "error": "connection_failed",
                    "message": f"Failed to connect to Jira: {connection_test['error']}"
                }), 400
            
            # Save configuration
            config = {
                "base_url": data["base_url"],
                "username": data["username"],
                "api_token": data["api_token"],  # In production, encrypt this
                "project_key": data["project_key"],
                "issue_type": data.get("issue_type", "Task")
            }
            save_jira_config(config)
            
            return jsonify({
                "success": True,
                "message": "Jira configuration saved successfully"
            })
            
        except Exception as e:
            app.logger.error(f"Error saving Jira config: {e}")
            return jsonify({
                "success": False,
                "error": "server_error",
                "message": "Failed to save Jira configuration"
            }), 500

@app.route("/jira-upload", methods=["POST"])
@login_required
def upload_to_jira():
    """Upload selected scenarios/test cases to Jira"""
    try:
        data = request.get_json()
        
        # Validate input
        if not data.get("items") or not data.get("item_type"):
            return jsonify({
                "success": False,
                "error": "validation_error",
                "message": "Missing items or item_type"
            }), 400
        # Get Jira configuration
        config = get_jira_config()
        if not config.get("api_token"):
            return jsonify({
                "success": False,
                "error": "not_configured",
                "message": "Jira not configured. Please configure Jira settings first."
            }), 400
        # Initialize Jira client
        jira_client = JiraClient(
            config["base_url"],
            config["username"],
            config["api_token"]
        )
        # Get session data
        session_data = get_session_data()
        testing_culture = session_data.get("testing_culture", "traditional")
        # Process items
        results = []
        item_type = data["item_type"]  # "scenarios" or "test_cases"
        items_data = session_data.get(item_type, [])
        
        for item_id in data["items"]:
            # Find the item
            item = next((item for item in items_data if item["id"] == item_id), None)
            if not item:
                results.append({
                    "id": item_id,
                    "success": False,
                    "error": "Item not found"
                })
                continue
            # Format for Jira
            if item_type == "scenarios":
                summary = f"[TEST SCENARIO] {item['title']}"
                description = format_scenario_for_jira(item, testing_culture)
                labels = ["test-scenario", "automation-ready", item.get('priority', 'medium').lower()]
            else:  # test_cases
                summary = f"[TEST CASE] {item['title']}"
                description = format_scenario_for_jira(item, testing_culture)  # Reuse same formatter
                labels = ["test-case", "automation-ready", item.get('priority', 'medium').lower()]
            
            # Add testing culture label
            labels.append(f"testing-culture-{testing_culture}")
            
            # Create Jira issue
            result = jira_client.create_issue(
                project_key=config["project_key"],
                issue_type=config.get("issue_type", "Task"),
                summary=summary,
                description=description,
                labels=labels,
                priority=item.get('priority', 'Medium')
            )
            
            if result["success"]:
                issue_key = result["issue"]["key"]
                issue_url = f"{config['base_url']}/browse/{issue_key}"
                results.append({
                    "id": item_id,
                    "success": True,
                    "jira_key": issue_key,
                    "jira_url": issue_url,
                    "title": item["title"]
                })
            else:
                results.append({
                    "id": item_id,
                    "success": False,
                    "error": result["error"],
                    "title": item["title"]
                })
        
        # Summary
        successful = len([r for r in results if r["success"]])
        failed = len(results) - successful
        
        return jsonify({
            "success": True,
            "results": results,
            "summary": {
                "total": len(results),
                "successful": successful,
                "failed": failed
            }
        })
        
    except Exception as e:
        app.logger.error(f"Error uploading to Jira: {e}")
        return jsonify({
            "success": False,
            "error": "server_error",
            "message": "Failed to upload to Jira"
        }), 500

# AI Provider Management Routes and Functions
@app.route("/set-provider", methods=["POST"])
@login_required
def set_provider():
    """Set AI provider configuration"""
    try:
        data = request.get_json()
        provider = data.get('provider', 'azure')
        
        if provider == 'openrouter':
            api_key = data.get('api_key', '').strip()
            model = data.get('model', '').strip()
            
            if not api_key:
                return jsonify({
                    "success": False,
                    "message": "API key is required for OpenRouter"
                }), 400
            
            if not model:
                return jsonify({
                    "success": False,
                    "message": "Model selection is required for OpenRouter"
                }), 400
            
            # Test OpenRouter connection
            test_result = test_openrouter_connection(api_key, model)
            if not test_result["success"]:
                return jsonify({
                    "success": False,
                    "message": f"OpenRouter connection failed: {test_result['error']}"
                }), 400
            
            # Store in session
            session["ai_provider"] = "openrouter"
            session["openrouter_api_key"] = api_key
            session["openrouter_model"] = model
            
            # Save to config file (stretch feature)
            save_provider_config({
                "provider": "openrouter",
                "model": model
                # Note: We don't save API key to file for security
            })
            
        else:
            # Azure OpenAI (default)
            session["ai_provider"] = "azure"
            session.pop("openrouter_api_key", None)
            session.pop("openrouter_model", None)
            
            # Save to config file
            save_provider_config({
                "provider": "azure"
            })
        
        app.logger.info(f"AI provider set to: {provider}")
        return jsonify({
            "success": True,
            "message": f"AI provider set to {provider}"
        })
        
    except Exception as e:
        app.logger.error(f"Error setting AI provider: {e}")
        return jsonify({
            "success": False,
            "message": "Failed to save AI provider settings"
        }), 500

@app.route("/get-provider-settings", methods=["GET"])
@login_required
def get_provider_settings():
    """Get current AI provider settings"""
    try:
        # Load from session first, then from config file
        provider = session.get("ai_provider", "azure")
        model = session.get("openrouter_model", "")
        
        # If not in session, try loading from config file
        if provider == "azure":
            config = load_provider_config()
            if config:
                provider = config.get("provider", "azure")
                model = config.get("model", "")
        
        settings = {
            "provider": provider,
            "model": model
        }
        
        return jsonify({
            "success": True,
            "settings": settings
        })
        
    except Exception as e:
        app.logger.error(f"Error getting provider settings: {e}")
        return jsonify({
            "success": False,
            "message": "Failed to load provider settings"
        }), 500

def test_openrouter_connection(api_key, model):
    """Test OpenRouter API connection"""
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://testweaver.ai",
            "X-Title": "TestWeaver.AI"
        }
        
        # Simple test request
        test_data = {
            "model": model,
            "messages": [
                {"role": "user", "content": "Hello, this is a connection test."}
            ],
            "max_tokens": 10
        }
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=test_data,
            timeout=30
        )
        
        if response.status_code == 200:
            return {"success": True}
        else:
            error_msg = f"HTTP {response.status_code}"
            try:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", error_msg)
            except:
                pass
            return {"success": False, "error": error_msg}
            
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Connection timeout"}
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": f"Connection error: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}

def call_openrouter_api(messages, model, api_key, max_tokens=16384):
    """Call OpenRouter API"""
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://testweaver.ai",
            "X-Title": "TestWeaver.AI"
        }
        
        data = {
            "model": model,
            "messages": messages,
            "max_tokens": max_tokens
        }
        
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=data,
            timeout=120
        )
        
        if response.status_code == 200:
            result = response.json()
            return {
                "success": True,
                "content": result["choices"][0]["message"]["content"]
            }
        else:
            error_msg = f"HTTP {response.status_code}"
            try:
                error_data = response.json()
                error_msg = error_data.get("error", {}).get("message", error_msg)
            except:
                pass
            return {"success": False, "error": error_msg}
            
    except Exception as e:
        app.logger.error(f"OpenRouter API call failed: {e}")
        return {"success": False, "error": str(e)}

def get_ai_response(messages, max_tokens=16384):
    """Get AI response using configured provider"""
    provider = session.get("ai_provider", "azure")
    
    if provider == "openrouter":
        api_key = session.get("openrouter_api_key")
        model = session.get("openrouter_model")
        
        if not api_key or not model:
            app.logger.warning("OpenRouter configured but missing credentials, falling back to Azure")
            return get_azure_ai_response(messages, max_tokens)
        
        result = call_openrouter_api(messages, model, api_key, max_tokens)
        
        if result["success"]:
            return result["content"]
        else:
            app.logger.warning(f"OpenRouter failed: {result['error']}, falling back to Azure")
            return get_azure_ai_response(messages, max_tokens)
    
    else:
        return get_azure_ai_response(messages, max_tokens)

def get_azure_ai_response(messages, max_tokens=16384):
    """Get response from Azure OpenAI"""
    if not client:
        raise Exception("Azure OpenAI client not available")
    
    completion = client.chat.completions.create(
        messages=messages,
        max_completion_tokens=max_tokens,
        model=AZURE_OPENAI_DEPLOYMENT
    )
    
    return completion.choices[0].message.content

def save_provider_config(config):
    """Save provider configuration to file"""
    try:
        os.makedirs("generated", exist_ok=True)
        config_path = "generated/config.json"
        
        # Load existing config if it exists
        existing_config = {}
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    existing_config = json.load(f)
            except:
                pass
        
        # Update with new provider config
        existing_config.update(config)
        
        # Save updated config
        with open(config_path, 'w') as f:
            json.dump(existing_config, f, indent=2)
            
    except Exception as e:
        app.logger.error(f"Failed to save provider config: {e}")

def load_provider_config():
    """Load provider configuration from file"""
    try:
        config_path = "generated/config.json"
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
    except Exception as e:
        app.logger.error(f"Failed to load provider config: {e}")
    return None

if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    app.logger.info("TestWeaver.AI - Azure OpenAI Integration")
    app.logger.info("Features: AI Scenarios → Test Cases → Enhanced UI → Azure OpenAI")
    app.logger.info("Powered exclusively by Azure OpenAI with Managed Identity")

    # Use PORT environment variable for production deployment (Railway provides this)
    port = int(os.getenv('PORT', 5000))
    host = os.getenv('HOST', '0.0.0.0')

    app.logger.info(f"Server starting on {host}:{port}")

    # Disable debug mode in production (only enable if FLASK_DEBUG=true)
    debug_mode = os.getenv('FLASK_DEBUG', 'false').lower() == 'true'

    app.run(debug=debug_mode, host=host, port=port)
