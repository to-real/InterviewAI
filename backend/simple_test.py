#!/usr/bin/env python3
"""
Simple test for InterviewAI backend services
"""
import asyncio
import os
from services.session_manager import SessionManager
from services.openrouter_provider import create_openrouter_llm


async def test_session_manager():
    """Test SessionManager functionality"""
    print("Testing SessionManager...")

    sm = SessionManager()

    # Create session
    session_id = await sm.create_session(
        resume_text="Test resume content",
        target_position="ai_pm_junior"
    )
    print(f"Session created: {session_id}")

    # Add interview round
    await sm.add_interview_round(
        session_id=session_id,
        round_number=1,
        question="Tell me about your experience"
    )
    print("Interview round added")

    # Submit answer
    await sm.submit_answer(
        session_id=session_id,
        round_number=1,
        answer="I have 3 years of experience..."
    )
    print("Answer submitted")

    # Get status
    session = await sm.get_session(session_id)
    print(f"Session status: {session.status}")

    # Get statistics
    stats = await sm.get_session_count()
    print(f"Session statistics: {stats}")

    return True


async def test_openrouter():
    """Test OpenRouter integration"""
    print("Testing OpenRouter integration...")

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or "your-key-here" in api_key:
        print("No valid API key found, skipping test")
        return True

    try:
        llm = create_openrouter_llm(api_key)
        response = await llm.aask("Hello! Please respond briefly.")
        print(f"OpenRouter response: {response[:100]}...")
        return True
    except Exception as e:
        print(f"OpenRouter test failed: {e}")
        return False


async def test_interview_service():
    """Test InterviewService if API key is available"""
    print("Testing InterviewService...")

    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or "your-key-here" in api_key:
        print("No valid API key found, skipping InterviewService test")
        return True

    try:
        from services.interview_service import InterviewService
        service = InterviewService()

        # Start interview
        result = await service.start_interview(
            resume_text="Test candidate with AI product management experience",
            target_position="ai_pm_junior"
        )
        print(f"Interview started: {result['session_id']}")
        print(f"First question: {result['first_question']['question'][:50]}...")

        # Submit answer
        answer_result = await service.submit_answer(
            session_id=result['session_id'],
            round_number=1,
            answer="I have experience building AI products that solve real user problems."
        )
        print(f"Answer evaluated: {answer_result['evaluation']['overall_score']}/10")

        return True
    except Exception as e:
        print(f"InterviewService test failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("InterviewAI Backend - Simple Test Suite")
    print("=" * 50)

    # Test 1: SessionManager
    test1 = await test_session_manager()

    # Test 2: OpenRouter
    test2 = await test_openrouter()

    # Test 3: InterviewService (if API key available)
    test3 = await test_interview_service()

    print("\n" + "=" * 50)
    if test1 and test2 and test3:
        print("All tests passed!")
        return True
    else:
        print("Some tests failed!")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)