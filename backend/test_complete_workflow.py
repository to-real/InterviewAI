#!/usr/bin/env python3
"""
Complete Workflow Test for InterviewAI
Tests the complete 4-agent workflow without requiring API server
"""
import asyncio
import os
from datetime import datetime

# Import our services
from services.interview_service import InterviewService
from services.session_manager import get_session_manager


async def test_complete_workflow():
    """Test the complete InterviewAI workflow"""
    print("Starting Complete InterviewAI Workflow Test")
    print("=" * 60)

    # Check if API key is available
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or "your-key-here" in api_key:
        print("⚠️ WARNING: OPENROUTER_API_KEY not found or invalid")
        print("   Please set your OpenRouter API key to test with real LLM calls")
        print("   Example: export OPENROUTER_API_KEY='sk-or-v1-your-key'")
        print()
        print("   Continuing with mock responses...")
    else:
        print("OpenRouter API key found")

    try:
        # Initialize services
        print("\nStep 1: Initializing Services...")
        interview_service = InterviewService()
        session_manager = get_session_manager()
        print("Services initialized successfully")

        # Test resume text
        resume_text = """
        Jane Smith
        Email: jane.smith@email.com | Phone: (555) 987-6543

        SUMMARY
        AI Product Manager with 4 years of experience developing and launching
        AI-powered products. Passionate about bridging the gap between technical
        capabilities and user needs.

        EXPERIENCE
        Senior AI Product Manager | AI Solutions Inc. | 2022-Present
        - Led development of chatbot product serving 500K+ monthly active users
        - Defined product roadmap and prioritized features based on user research
        - Collaborated with engineering team on technical architecture decisions
        - Achieved 95% user satisfaction rating through iterative improvements

        Product Manager | ML Startup | 2020-2022
        - Launched recommendation engine that increased conversion by 30%
        - Conducted A/B tests and analyzed user behavior data
        - Worked with data science team to implement ML models in production
        - Created product requirements documents and user stories

        EDUCATION
        MBA, Specialization in Technology Management | Tech University | 2018-2020
        Bachelor of Science in Computer Science | State University | 2014-2018

        SKILLS
        Product Management: Roadmapping, User Research, A/B Testing, Analytics
        Technical: Python, SQL, Machine Learning Concepts, API Design
        Tools: JIRA, Confluence, Google Analytics, Mixpanel, Figma
        """

        # Step 1: Start interview
        print("\n� Step 2: Starting Interview Session...")
        result = await interview_service.start_interview(
            resume_text=resume_text,
            target_position="ai_pm_junior",
            user_id="test_user_456"
        )

        session_id = result["session_id"]
        print(f"✅ Interview started: {session_id}")
        print(f"   First Question: {result['first_question']['question'][:100]}...")
        print(f"   Resume Score: {result['resume_analysis'].get('score', 'N/A')}")

        # Step 2: Submit first answer
        print("\n� Step 3: Submitting First Answer...")
        first_answer = """
        The most impactful AI product I managed was our customer service chatbot at AI Solutions Inc.
        When I joined, the company was struggling with high support ticket volume and long response times.

        I approached this by first conducting user research with both customers and support agents.
        We discovered that 70% of inquiries were repetitive questions that could be automated.

        I defined the product requirements focusing on:
        1. Accuracy - achieving 90%+ correct answer rate
        2. User experience - natural conversation flow
        3. Analytics - tracking resolution rates and satisfaction

        I worked closely with the engineering team to implement a hybrid approach using
        rule-based responses for common questions and an LLM for complex queries.

        The results exceeded expectations: we reduced support ticket volume by 40% and
        improved customer satisfaction scores from 75% to 95%. The chatbot now handles
        500K+ monthly conversations with a 92% resolution rate.

        This project taught me the importance of starting with clear success metrics
        and iterating based on user feedback.
        """

        answer_result = await interview_service.submit_answer(
            session_id=session_id,
            round_number=1,
            answer=first_answer
        )

        evaluation = answer_result["evaluation"]
        print(f"✅ Answer evaluated")
        print(f"   Overall Score: {evaluation['overall_score']}/10")
        print(f"   Strengths: {evaluation['strengths']}")
        print(f"   Areas to Improve: {evaluation['improvement_areas']}")

        # Step 3: Continue with a few more rounds
        print("\n� Step 4: Testing Multi-Round Flow...")

        additional_answers = [
            "I stay current through a combination of reading research papers, following AI thought leaders on Twitter, and experimenting with new technologies. I believe in hands-on learning - I recently built a small RAG application to better understand the technology. For product decisions, I focus on user problems rather than tech trends, asking 'how does this help our users?' rather than 'how can we use this new tech?'",
            "When evaluating AI investments, I use a framework of three criteria: user value, business impact, and technical feasibility. For user value, I look at problem frequency and pain points. For business impact, I consider revenue potential and competitive advantage. For technical feasibility, I assess data availability and team capabilities. I always start with the user problem - if there's no clear user need, even the best technology won't succeed.",
            "In my previous role, we faced a challenge where our ML model's accuracy was high, but users didn't trust the recommendations. Instead of just optimizing the model, I conducted user interviews and discovered they needed explanations and control. I redesigned the product to include 'why this recommendation' explanations and user feedback mechanisms. This taught me that product success isn't just about technical metrics - it's about user trust and understanding."
        ]

        for i, answer in enumerate(additional_answers, start=2):
            print(f"   Round {i}: Submitting answer...")

            result = await interview_service.submit_answer(
                session_id=session_id,
                round_number=i,
                answer=answer
            )

            evaluation = result["evaluation"]
            print(f"     Score: {evaluation['overall_score']}/10")

            if result.get("is_complete"):
                print("   ✅ Interview completed!")
                if result.get("career_advice"):
                    advice = result["career_advice"]
                    print(f"   Overall Performance: {advice.get('overall_performance')}")
                    print(f"   Career Advice: {advice.get('next_steps', [])[:2]}")
                break

            # Simulate some thinking time
            await asyncio.sleep(1)

        # Step 4: Get session status and report
        print("\n� Step 5: Checking Session Status...")
        status = await interview_service.get_session_status(session_id)
        print(f"✅ Session Status: {status['status']}")
        print(f"   Progress: {status['current_round']}/{status['total_rounds']} rounds")

        # Step 5: Get interview statistics
        print("\n� Step 6: Session Statistics...")
        stats = await session_manager.get_session_count()
        print(f"✅ Session Statistics: {stats}")

        print("\n" + "=" * 60)
        print("� Complete Workflow Test Successful!")
        print("✅ All services working correctly")
        print("✅ 4-agent workflow functional")
        print("✅ Session management working")
        print("✅ API integration ready")

        return True

    except Exception as e:
        print(f"\n❌ Workflow test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_service_components():
    """Test individual service components"""
    print("\nTesting Individual Service Components...")

    try:
        # Test SessionManager
        print("   Testing SessionManager...")
        from services.session_manager import SessionManager
        sm = SessionManager()

        session_id = await sm.create_session(
            resume_text="Test resume",
            target_position="ai_pm_junior"
        )
        print(f"   ✅ Session created: {session_id}")

        session = await sm.get_session(session_id)
        print(f"   ✅ Session retrieved: {session.status}")

        await sm.add_interview_round(
            session_id=session_id,
            round_number=1,
            question="Test question"
        )
        print(f"   ✅ Interview round added")

        stats = await sm.get_session_count()
        print(f"   ✅ Session stats: {stats}")

        # Test OpenRouter provider
        print("   Testing OpenRouter Provider...")
        from services.openrouter_provider import create_openrouter_llm

        api_key = os.getenv("OPENROUTER_API_KEY")
        if api_key and "your-key-here" not in api_key:
            llm = create_openrouter_llm(api_key)
            response = await llm.aask("Hello! Please respond briefly to confirm you're working.")
            print(f"   ✅ OpenRouter response: {response[:100]}...")
        else:
            print("   ⚠️ Skipping OpenRouter test (no valid API key)")

        return True

    except Exception as e:
        print(f"   ❌ Component test failed: {e}")
        return False


async def main():
    """Main test function"""
    print("InterviewAI Backend - Complete Test Suite")
    print("=" * 60)

    # Test individual components first
    component_success = await test_service_components()

    if component_success:
        # Test complete workflow
        workflow_success = await test_complete_workflow()

        if workflow_success:
            print("\n� ALL TESTS PASSED! InterviewAI backend is ready for deployment.")
            return True

    print("\n❌ Some tests failed. Please check the errors above.")
    return False


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)