#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Simple MetaGPT API Test
"""

import asyncio
import os

# Set basic environment to avoid config errors
os.environ["ANTHROPIC_API_KEY"] = "test-key"

async def test_imports():
    """Test basic MetaGPT imports"""
    print("Testing MetaGPT imports...")

    try:
        from metagpt.roles.role import Role
        print("SUCCESS: Role import")
    except Exception as e:
        print(f"FAIL: Role import - {e}")
        return False

    try:
        from metagpt.actions.action import Action
        print("SUCCESS: Action import")
    except Exception as e:
        print(f"FAIL: Action import - {e}")
        return False

    try:
        from metagpt.actions.action_node import ActionNode
        print("SUCCESS: ActionNode import")
    except Exception as e:
        print(f"FAIL: ActionNode import - {e}")
        return False

    try:
        from metagpt.team import Team
        print("SUCCESS: Team import")
    except Exception as e:
        print(f"FAIL: Team import - {e}")
        return False

    try:
        from metagpt.environment import Environment
        print("SUCCESS: Environment import")
    except Exception as e:
        print(f"FAIL: Environment import - {e}")
        return False

    try:
        from metagpt.schema import Message
        print("SUCCESS: Message import")
    except Exception as e:
        print(f"FAIL: Message import - {e}")
        return False

    return True

async def test_basic_creation():
    """Test basic object creation"""
    print("\nTesting basic object creation...")

    try:
        from metagpt.roles.role import Role
        from metagpt.actions.action import Action
        from metagpt.environment import Environment
        from metagpt.schema import Message

        # Test Environment
        env = Environment()
        print("SUCCESS: Environment created")

        # Test Message
        msg = Message(content="test", send_to="test")
        print("SUCCESS: Message created")

        # Test simple Role (may fail due to config)
        try:
            class TestRole(Role):
                name: str = "Test"
                profile: str = "Test Profile"
                goal: str = "Test Goal"
                constraints: str = "Test Constraints"

            # This might fail due to LLM config requirements
            role = TestRole()
            print("SUCCESS: Role created")
        except Exception as e:
            print(f"EXPECTED: Role creation failed due to config - {e}")

        return True

    except Exception as e:
        print(f"FAIL: Object creation failed - {e}")
        return False

async def main():
    """Main test function"""
    print("Starting MetaGPT API test...\n")

    # Test imports
    import_ok = await test_imports()

    # Test basic creation
    creation_ok = await test_basic_creation()

    print(f"\nResults:")
    print(f"Imports: {'PASS' if import_ok else 'FAIL'}")
    print(f"Creation: {'PASS' if creation_ok else 'FAIL'}")

    if import_ok and creation_ok:
        print("\nCONCLUSION: MetaGPT framework is accessible!")
        print("Next step: Start implementing InterviewAI roles and actions")
    else:
        print("\nCONCLUSION: Need to resolve import/config issues")

if __name__ == "__main__":
    asyncio.run(main())