#!/usr/bin/env python3
"""
Debug test to verify OpenRouter API connection
"""
import asyncio
import os
from services.openrouter_provider import create_openrouter_llm


async def debug_openrouter_connection():
    """Debug OpenRouter connection with detailed logging"""
    print("=== OpenRouter API 连接调试测试 ===\n")

    # 1. 检查环境变量
    api_key = os.getenv("OPENROUTER_API_KEY")
    print(f"1. 环境变量检查:")
    print(f"   OPENROUTER_API_KEY 存在: {'是' if api_key else '否'}")
    if api_key:
        print(f"   API Key 长度: {len(api_key)}")
        print(f"   API Key 前缀: {api_key[:10]}...")
        print(f"   API Key 后缀: ...{api_key[-10:]}")

        # 检查是否是测试密钥
        if "your-key-here" in api_key.lower() or "test" in api_key.lower():
            print(f"   ⚠️  检测到测试密钥!")
        elif api_key.startswith("sk-or-v1"):
            print(f"   ✅ 检测到有效的 OpenRouter API key 格式")
        else:
            print(f"   ❓ 未知的 API key 格式")
    else:
        print(f"   ❌ 未找到 API key")
        return False

    print()

    # 2. 测试直接 HTTP 调用
    print(f"2. 直接 HTTP API 调用测试:")
    try:
        import httpx
        import json

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://interview-ai.com",
            "X-Title": "InterviewAI Debug Test"
        }

        payload = {
            "model": "anthropic/claude-sonnet-4",
            "messages": [{"role": "user", "content": "请回复'这是真实的Claude'来确认连接"}],
            "temperature": 0.1,
            "max_tokens": 50
        }

        print(f"   请求 URL: https://openrouter.ai/api/v1/chat/completions")
        print(f"   请求模型: {payload['model']}")
        print(f"   请求头: {headers}")

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload
            )

            print(f"   响应状态码: {response.status_code}")

            if response.status_code == 200:
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                print(f"   ✅ HTTP 调用成功!")
                print(f"   Claude 响应: {content}")
                print(f"   模型信息: {data.get('model', 'N/A')}")
                print(f"   Token 使用: {data.get('usage', {})}")
                return True
            else:
                print(f"   ❌ HTTP 调用失败!")
                print(f"   错误响应: {response.text}")
                return False

    except Exception as e:
        print(f"   ❌ HTTP 调用异常: {e}")
        return False

    print()

    # 3. 测试我们的 OpenRouter Provider
    print(f"3. 我们的 OpenRouter Provider 测试:")
    try:
        llm = create_openrouter_llm(api_key)
        print(f"   ✅ LLM 实例创建成功")

        response = await llm.aask("请回复'这是Provider的Claude'来确认")
        print(f"   ✅ Provider 调用成功!")
        print(f"   Provider 响应: {response}")
        return True

    except Exception as e:
        print(f"   ❌ Provider 调用失败: {e}")
        return False


async def debug_interview_service():
    """Debug InterviewService with real API calls"""
    print(f"\n=== InterviewService 调试测试 ===\n")

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or "your-key-here" in api_key:
        print("❌ 没有有效的 API key，跳过 InterviewService 测试")
        return False

    try:
        from services.interview_service import InterviewService

        service = InterviewService()
        print("✅ InterviewService 创建成功")

        # 测试简历分析
        print("\n测试简历分析...")
        resume_text = "测试用户：有3年AI产品经理经验，负责过推荐系统项目"
        analysis = await service._analyze_resume(resume_text, "ai_pm_junior")
        print(f"分析结果: {analysis['analysis'][:100]}...")

        # 测试问题生成
        print("\n测试问题生成...")
        question = await service._generate_first_question(analysis, "ai_pm_junior")
        print(f"生成问题: {question['question']}")

        # 测试答案评估
        print("\n测试答案评估...")
        evaluation = await service._evaluate_answer(
            question["question"],
            "我主导了一个推荐系统项目，提升了25%的用户参与度",
            analysis,
            1
        )
        print(f"评估分数: {evaluation['overall_score']}/10")

        print("\n✅ InterviewService 所有测试通过!")
        return True

    except Exception as e:
        print(f"❌ InterviewService 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """运行所有调试测试"""
    print("InterviewAI Backend - 调试测试套件")
    print("=" * 60)

    # OpenRouter 连接测试
    openrouter_ok = await debug_openrouter_connection()

    # InterviewService 测试
    if openrouter_ok:
        interview_ok = await debug_interview_service()
    else:
        print("\n⚠️  OpenRouter 连接失败，跳过 InterviewService 测试")
        interview_ok = False

    print("\n" + "=" * 60)
    print("调试测试总结:")
    print(f"OpenRouter 连接: {'✅ 成功' if openrouter_ok else '❌ 失败'}")
    print(f"InterviewService: {'✅ 成功' if interview_ok else '❌ 失败'}")

    if openrouter_ok and interview_ok:
        print("\n🎉 所有测试通过! 确认在使用真实的 Claude API!")
    else:
        print("\n❌ 测试失败，需要检查 API 配置")

    return openrouter_ok and interview_ok


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)