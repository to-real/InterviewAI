#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
MetaGPT API验证测试
用于验证ActionNode和Role的实际API调用方式
"""

import asyncio
import os
from pydantic import BaseModel

# 设置基本的环境变量以避免配置错误
os.environ["ANTHROPIC_API_KEY"] = "test-key"  # 测试用，不会真正调用

async def test_action_node():
    """Verify ActionNode API"""
    print("Testing ActionNode API...")

    try:
        # Try to import and create ActionNode
        from metagpt.actions.action_node import ActionNode

        # Define test output model
        class TestOutput(BaseModel):
            name: str
            age: int
            description: str

        # Try to create ActionNode
        node = ActionNode(
            key="test_person",
            expected_type=TestOutput,
            instruction="Generate test person info with name, age, description",
            schema="json"
        )

        print("SUCCESS: ActionNode created")
        print(f"   - key: {node.key}")
        print(f"   - expected_type: {node.expected_type}")
        print(f"   - instruction: {node.instruction[:50]}...")

        # Skip fill method test without real API key
        print("SKIP: fill method test (requires real API key)")

        return True

    except ImportError as e:
        print(f"FAIL: Import failed: {e}")
        return False
    except Exception as e:
        print(f"FAIL: ActionNode creation failed: {e}")
        return False

async def test_role_basic():
    """验证Role基本功能"""
    print("\n🔍 测试Role基础API...")

    try:
        from metagpt.roles.role import Role, RoleContext

        # 创建简单Role
        class TestRole(Role):
            name: str = "TestRole"
            profile: str = "测试角色"
            goal: str = "测试目标"
            constraints: str = "测试约束"

        role = TestRole()
        print("✅ Role创建成功")
        print(f"   - name: {role.name}")
        print(f"   - profile: {role.profile}")
        print(f"   - goal: {role.goal}")

        # 测试RoleContext
        context = RoleContext()
        print(f"✅ RoleContext创建成功")
        print(f"   - state: {context.state}")
        print(f"   - todo: {context.todo}")

        return True

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ Role创建失败: {e}")
        return False

async def test_action_basic():
    """验证Action基本功能"""
    print("\n🔍 测试Action基础API...")

    try:
        from metagpt.actions.action import Action

        # 创建简单Action
        class TestAction(Action):
            name: str = "TestAction"
            desc: str = "测试动作"

        action = TestAction()
        print("✅ Action创建成功")
        print(f"   - name: {action.name}")
        print(f"   - desc: {action.desc}")

        return True

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ Action创建失败: {e}")
        return False

async def test_environment():
    """验证Environment基础功能"""
    print("\n🔍 测试Environment基础API...")

    try:
        from metagpt.environment import Environment

        # 创建Environment
        env = Environment()
        print("✅ Environment创建成功")

        return True

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ Environment创建失败: {e}")
        return False

async def test_team():
    """验证Team基础功能"""
    print("\n🔍 测试Team基础API...")

    try:
        from metagpt.team import Team
        from metagpt.context import Context

        # 创建Team
        context = Context()
        team = Team(context=context)
        print("✅ Team创建成功")
        print(f"   - investment: {team.investment}")

        return True

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ Team创建失败: {e}")
        return False

async def test_message():
    """验证Message基础功能"""
    print("\n🔍 测试Message基础API...")

    try:
        from metagpt.schema import Message

        # 创建Message
        msg = Message(
            content="测试消息",
            send_to="TestRole",
            cause_by="TestAction"
        )
        print("✅ Message创建成功")
        print(f"   - content: {msg.content}")
        print(f"   - send_to: {msg.send_to}")

        return True

    except ImportError as e:
        print(f"❌ 导入失败: {e}")
        return False
    except Exception as e:
        print(f"❌ Message创建失败: {e}")
        return False

async def main():
    """主测试函数"""
    print("🚀 开始MetaGPT API验证测试...\n")

    results = []

    # 运行各项测试
    tests = [
        ("ActionNode", test_action_node),
        ("Role", test_role_basic),
        ("Action", test_action_basic),
        ("Environment", test_environment),
        ("Team", test_team),
        ("Message", test_message),
    ]

    for test_name, test_func in tests:
        try:
            result = await test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name}测试异常: {e}")
            results.append((test_name, False))

    # 汇总结果
    print("\n" + "="*50)
    print("📊 测试结果汇总:")
    print("="*50)

    passed = 0
    total = len(results)

    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<15} {status}")
        if result:
            passed += 1

    print("="*50)
    print(f"总计: {passed}/{total} 测试通过")

    if passed == total:
        print("🎉 所有基础API验证通过！")
        print("💡 建议: 可以开始实现InterviewAI的具体逻辑")
    else:
        print("⚠️ 部分API验证失败")
        print("💡 建议: 需要调整API调用方式或检查环境配置")

    print("\n🔧 下一步行动:")
    print("1. 如果API验证通过，可以直接开始实现Role和Action")
    print("2. 如果API验证失败，需要查阅MetaGPT文档调整调用方式")
    print("3. 考虑先实现一个最简单的Role作为概念验证")

if __name__ == "__main__":
    asyncio.run(main())