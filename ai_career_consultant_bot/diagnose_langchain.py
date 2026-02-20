"""
Diagnostic script to check LangChain installation and available imports
"""

import sys

print("=" * 60)
print("LangChain Installation Diagnostics")
print("=" * 60)

# Check if langchain is installed
try:
    import langchain
    print(f"✅ langchain installed: version {langchain.__version__}")
except ImportError:
    print("❌ langchain NOT installed")
    print("   Run: pip install langchain")
    sys.exit(1)

# Check for specific modules
modules_to_check = [
    ("langchain.agents", "AgentExecutor"),
    ("langchain.agents", "create_openai_functions_agent"),
    ("langchain.agents", "create_tool_calling_agent"),
    ("langchain.agents", "create_react_agent"),
    ("langchain_core.tools", "tool"),
    ("langchain_text_splitters", "RecursiveCharacterTextSplitter"),
    ("langchain_openai", "ChatOpenAI"),
    ("langchain_community.vectorstores", "FAISS"),
]

print("\n" + "=" * 60)
print("Checking Available Imports")
print("=" * 60)

available_imports = []
missing_imports = []

for module_name, class_name in modules_to_check:
    try:
        module = __import__(module_name, fromlist=[class_name])
        getattr(module, class_name)
        print(f"✅ {module_name}.{class_name}")
        available_imports.append((module_name, class_name))
    except (ImportError, AttributeError) as e:
        print(f"❌ {module_name}.{class_name} - {type(e).__name__}")
        missing_imports.append((module_name, class_name))

# Check what's actually in langchain.agents
print("\n" + "=" * 60)
print("What's in langchain.agents module:")
print("=" * 60)

try:
    import langchain.agents as agents_module
    agent_contents = [item for item in dir(agents_module) if not item.startswith('_')]
    print(f"Found {len(agent_contents)} items:")
    for item in sorted(agent_contents)[:20]:  # Show first 20
        print(f"  - {item}")
    if len(agent_contents) > 20:
        print(f"  ... and {len(agent_contents) - 20} more")
except Exception as e:
    print(f"Error inspecting langchain.agents: {e}")

# Recommendations
print("\n" + "=" * 60)
print("Recommendations")
print("=" * 60)

if missing_imports:
    print("\n⚠️  Missing imports detected. Run:")
    packages_needed = set()
    for module_name, _ in missing_imports:
        if "langchain_core" in module_name:
            packages_needed.add("langchain-core")
        elif "langchain_text_splitters" in module_name:
            packages_needed.add("langchain-text-splitters")
        elif "langchain_openai" in module_name:
            packages_needed.add("langchain-openai")
        elif "langchain_community" in module_name:
            packages_needed.add("langchain-community")
    
    if packages_needed:
        print(f"\n   pip install {' '.join(packages_needed)}")
    print("\n   Or reinstall everything:")
    print("   pip install --upgrade langchain langchain-core langchain-community langchain-openai langchain-text-splitters")
else:
    print("✅ All required imports are available!")

print("\n" + "=" * 60)
print("Next Steps")
print("=" * 60)
print("1. Install any missing packages (see recommendations above)")
print("2. Run this script again to verify")
print("3. Then run: streamlit run app.py")
print("=" * 60)