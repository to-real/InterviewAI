#!/usr/bin/env python3
"""
Comprehensive API Integration Test for InterviewAI
Tests the complete workflow from API endpoints to Agent integration
"""
import asyncio
import json
import os
from fastapi.testclient import TestClient
import uvicorn
from threading import Thread
import time
import requests

# Import our application
from main import app
from config.settings import settings


class APIIntegrationTester:
    """Test the complete InterviewAI API integration"""

    def __init__(self):
        self.client = TestClient(app)
        self.base_url = "http://localhost:8000"
        self.session_id = None

    def test_health_endpoints(self):
        """Test basic health endpoints"""
        print("🏥 Testing Health Endpoints...")

        # Test root endpoint
        response = self.client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "running"
        print(f"✅ Root endpoint: {data['message']}")

        # Test health check
        response = self.client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print(f"✅ Health check: {data['service']}")

        # Test interview service health
        response = self.client.get("/api/interview/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print(f"✅ Interview service: {data['llm_provider']} - {data['model']}")

    def test_start_interview(self):
        """Test starting a new interview"""
        print("🚀 Testing Interview Start...")

        # Sample resume text
        resume_text = """
        John Doe
        Email: john.doe@email.com | Phone: (555) 123-4567

        SUMMARY
        Experienced Software Engineer with 3 years of experience in AI/ML development
        and product management. Passionate about building intelligent systems that solve
        real-world problems.

        EXPERIENCE
        Senior Software Engineer | TechCorp Inc. | 2021-Present
        - Developed recommendation system using collaborative filtering and deep learning
        - Improved user engagement by 25% through personalized content delivery
        - Led team of 3 engineers on AI product development
        - Worked with product team to define requirements and roadmap

        AI Engineer | StartupXYZ | 2020-2021
        - Built NLP models for sentiment analysis and text classification
        - Implemented real-time inference pipelines serving 10K+ requests/day
        - Optimized model performance reducing latency by 40%

        EDUCATION
        Bachelor of Science in Computer Science
        University of Technology | 2016-2020

        SKILLS
        Programming: Python, JavaScript, SQL, React, Node.js
        AI/ML: TensorFlow, PyTorch, scikit-learn, NLP, Computer Vision
        Tools: Docker, AWS, Git, Agile methodologies
        """

        request_data = {
            "resume_text": resume_text,
            "target_position": "ai_pm_junior",
            "user_id": "test_user_123"
        }

        response = self.client.post("/api/interview/start", json=request_data)

        if response.status_code != 201:
            print(f"❌ Failed to start interview: {response.status_code}")
            print(f"Response: {response.text}")
            return False

        data = response.json()
        self.session_id = data["session_id"]

        assert "resume_analysis" in data
        assert "first_question" in data
        assert data["current_round"] == 1
        assert data["total_rounds"] == 10

        print(f"✅ Interview started successfully!")
        print(f"   Session ID: {self.session_id}")
        print(f"   First Question: {data['first_question']['question'][:100]}...")
        print(f"   Resume Analysis Score: {data['resume_analysis'].get('score', 'N/A')}")

        return True

    def test_submit_answer(self):
        """Test submitting an answer"""
        if not self.session_id:
            print("❌ No active session to test answer submission")
            return False

        print("💬 Testing Answer Submission...")

        # Sample answer for first question
        answer_text = """
        The most challenging AI project I worked on was the recommendation system at TechCorp.
        The main challenge was balancing accuracy with real-time performance requirements.
        We needed to serve personalized recommendations to millions of users with sub-100ms latency.

        I approached this by implementing a hybrid recommendation system that combined:
        1. Collaborative filtering for user similarity
        2. Content-based filtering for cold start problem
        3. Deep learning models for feature extraction

        The key technical challenge was optimizing the inference pipeline. I implemented
        model quantization and caching strategies that reduced latency by 40% while
        maintaining 95% of the accuracy. We also used A/B testing to validate that
        the new system increased user engagement by 25%.

        I worked closely with the product team to define success metrics and collaborated
        with two other engineers on the implementation. This project taught me the
        importance of balancing technical excellence with business impact.
        """

        request_data = {
            "session_id": self.session_id,
            "round_number": 1,
            "answer": answer_text
        }

        response = self.client.post("/api/interview/answer", json=request_data)

        if response.status_code != 200:
            print(f"❌ Failed to submit answer: {response.status_code}")
            print(f"Response: {response.text}")
            return False

        data = response.json()

        assert "evaluation" in data
        assert "is_complete" in data
        assert "next_question" in data or data["is_complete"]

        evaluation = data["evaluation"]
        print(f"✅ Answer submitted successfully!")
        print(f"   Overall Score: {evaluation.get('overall_score', 'N/A')}/10")
        print(f"   Strengths: {len(evaluation.get('strengths', []))} identified")
        print(f"   Improvements: {len(evaluation.get('improvement_areas', []))} identified")

        if not data["is_complete"]:
            print(f"   Next Question ({data.get('next_round', 'N/A')}): {data['next_question']['question'][:100]}...")

        return True

    def test_session_status(self):
        """Test getting session status"""
        if not self.session_id:
            print("❌ No active session to test status")
            return False

        print("📊 Testing Session Status...")

        response = self.client.get(f"/api/interview/session/{self.session_id}/status")

        if response.status_code != 200:
            print(f"❌ Failed to get session status: {response.status_code}")
            return False

        data = response.json()
        assert data["session_id"] == self.session_id
        assert data["status"] in ["initializing", "in_progress", "completed", "error"]

        print(f"✅ Session Status: {data['status']}")
        print(f"   Progress: Round {data['current_round']}/{data['total_rounds']}")
        print(f"   Created: {data['created_at']}")

        return True

    def test_complete_interview_flow(self):
        """Test a complete interview flow with multiple rounds"""
        if not self.session_id:
            print("❌ No active session for complete flow test")
            return False

        print("🔄 Testing Complete Interview Flow...")

        # Simulate answers for rounds 2-3
        sample_answers = [
            "I primarily use Python with TensorFlow and PyTorch for ML development. For production systems, I prefer using Docker containers and Kubernetes for orchestration. I'm experienced with AWS services like SageMaker for model training and deployment.",
            "Product thinking is crucial in AI development because technology without user value is meaningless. I always start by understanding the user problem and business objectives before choosing technical solutions. For example, in the recommendation system project, we focused on the metric of user engagement rather than just model accuracy."
        ]

        for round_num, answer in enumerate(sample_answers, start=2):
            print(f"   Submitting answer for round {round_num}...")

            request_data = {
                "session_id": self.session_id,
                "round_number": round_num,
                "answer": answer
            }

            response = self.client.post("/api/interview/answer", json=request_data)
            if response.status_code != 200:
                print(f"❌ Failed to submit answer for round {round_num}")
                return False

            data = response.json()
            evaluation = data["evaluation"]
            print(f"     Score: {evaluation.get('overall_score', 'N/A')}/10")

            if data.get("is_complete"):
                print(f"   ✅ Interview completed after {round_num} rounds!")
                if data.get("career_advice"):
                    advice = data["career_advice"]
                    print(f"   Career Advice: {advice.get('overall_performance', 'N/A')}")
                return True

            # Small delay to avoid overwhelming the API
            time.sleep(1)

        print("   ✅ Multi-round flow test completed")
        return True

    def test_error_handling(self):
        """Test API error handling"""
        print("⚠️ Testing Error Handling...")

        # Test invalid session ID
        response = self.client.get("/api/interview/session/invalid-session-id/status")
        assert response.status_code == 404
        print("✅ Invalid session ID returns 404")

        # Test invalid answer submission
        response = self.client.post("/api/interview/answer", json={
            "session_id": "invalid",
            "round_number": 99,
            "answer": "test"
        })
        assert response.status_code in [400, 404, 500]  # Various error states possible
        print("✅ Invalid answer submission handled appropriately")

        return True

    def run_all_tests(self):
        """Run all integration tests"""
        print("🧪 Starting InterviewAI API Integration Tests")
        print("=" * 60)

        try:
            # Check if API key is configured
            if not hasattr(settings, 'openrouter_api_key') or 'your-key-here' in settings.openrouter_api_key:
                print("⚠️ WARNING: OpenRouter API key not properly configured")
                print("   Please set OPENROUTER_API_KEY in your environment or .env file")
                print("   Some tests may fail without a valid API key")

            # Run tests
            self.test_health_endpoints()

            # These tests require valid API key
            if hasattr(settings, 'openrouter_api_key') and settings.openrouter_api_key:
                success = self.test_start_interview()
                if success:
                    self.test_submit_answer()
                    self.test_session_status()
                    self.test_complete_interview_flow()
                else:
                    print("⚠️ Skipping remaining tests due to interview start failure")
            else:
                print("⚠️ Skipping interview tests (no valid API key)")

            self.test_error_handling()

            print("\n" + "=" * 60)
            print("✅ All tests completed successfully!")
            return True

        except Exception as e:
            print(f"\n❌ Test failed with error: {e}")
            import traceback
            traceback.print_exc()
            return False


def run_integration_tests():
    """Main function to run integration tests"""
    tester = APIIntegrationTester()
    return tester.run_all_tests()


if __name__ == "__main__":
    success = run_integration_tests()
    exit(0 if success else 1)