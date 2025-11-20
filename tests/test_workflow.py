"""
Unit tests for the AI automation workflow.
Tests verify agent behavior, workflow orchestration, and data flow.
"""

import json
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import tempfile
import os

from ai_automation.workflow import load_papers, run_workflow
from ai_automation.agents import ClassificationAgent, TopicSummaryAgent


class TestLoadPapers:
    """Test paper loading functionality."""

    def test_load_papers_valid_json(self):
        """Test loading valid JSON file with papers."""
        # Create temporary JSON file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            test_data = [
                {"id": "t1", "title": "Test Paper", "abstract": "Test abstract"}
            ]
            json.dump(test_data, f)
            temp_path = f.name

        try:
            papers = load_papers(temp_path)
            assert len(papers) == 1
            assert papers[0]["id"] == "t1"
            assert papers[0]["title"] == "Test Paper"
        finally:
            os.unlink(temp_path)

    def test_load_papers_empty_list(self):
        """Test loading empty papers list."""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump([], f)
            temp_path = f.name

        try:
            papers = load_papers(temp_path)
            assert papers == []
        finally:
            os.unlink(temp_path)


class TestClassificationAgent:
    """Test ClassificationAgent behavior."""

    @patch('ai_automation.agents.get_llm')
    def test_classify_returns_valid_structure(self, mock_get_llm):
        """Test that classification returns expected JSON structure."""
        # Mock LLM to avoid actual API calls
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        agent = ClassificationAgent()
        
        # Replace the entire chain with a mock
        mock_response = Mock()
        mock_response.content = '{"topic": "Machine Learning", "confidence": 0.9, "reason": "Test reason"}'
        mock_chain = Mock()
        mock_chain.invoke = Mock(return_value=mock_response)
        agent.chain = mock_chain

        result = agent.classify("Test abstract about neural networks")

        assert "topic" in result
        assert "confidence" in result
        assert "reason" in result
        assert result["topic"] == "Machine Learning"

    @patch('ai_automation.agents.get_llm')
    def test_classify_handles_invalid_json(self, mock_get_llm):
        """Test that classification handles invalid JSON gracefully."""
        # Mock LLM to avoid actual API calls
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        agent = ClassificationAgent()
        
        # Replace the entire chain with a mock that returns invalid JSON
        mock_response = Mock()
        mock_response.content = "This is not valid JSON"
        mock_chain = Mock()
        mock_chain.invoke = Mock(return_value=mock_response)
        agent.chain = mock_chain

        result = agent.classify("Test abstract")

        # Should return fallback structure
        assert "topic" in result
        assert isinstance(result["topic"], str)


class TestTopicSummaryAgent:
    """Test TopicSummaryAgent behavior."""

    @patch('ai_automation.agents.get_llm')
    def test_summarize_topic_returns_markdown(self, mock_get_llm):
        """Test that topic summarization returns Markdown string."""
        # Mock LLM to avoid actual API calls
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        agent = TopicSummaryAgent()
        
        # Replace the entire chain with a mock
        mock_response = Mock()
        mock_response.content = "# Test Topic\n## Summary\n- Key point 1\nTotal papers: 1"
        mock_chain = Mock()
        mock_chain.invoke = Mock(return_value=mock_response)
        agent.chain = mock_chain
        
        papers = [
            {"title": "Paper 1", "abstract": "Abstract 1"}
        ]
        result = agent.summarize_topic("Test Topic", papers)

        assert isinstance(result, str)
        assert "# Test Topic" in result
        assert "Total papers: 1" in result

    @patch('ai_automation.agents.get_llm')
    def test_summarize_topic_with_multiple_papers(self, mock_get_llm):
        """Test summarization with multiple papers."""
        # Mock LLM to avoid actual API calls
        mock_llm = Mock()
        mock_get_llm.return_value = mock_llm

        agent = TopicSummaryAgent()
        
        # Replace the entire chain with a mock
        mock_response = Mock()
        mock_response.content = "# Topic\n## Summary\n- Point 1\nTotal papers: 2"
        mock_chain = Mock()
        mock_chain.invoke = Mock(return_value=mock_response)
        agent.chain = mock_chain
        
        papers = [
            {"title": "Paper 1", "abstract": "Abstract 1"},
            {"title": "Paper 2", "abstract": "Abstract 2"}
        ]
        result = agent.summarize_topic("Topic", papers)

        assert "Total papers: 2" in result


class TestWorkflowIntegration:
    """Test end-to-end workflow with mocked agents."""

    @patch('ai_automation.workflow.TopicSummaryAgent')
    @patch('ai_automation.workflow.ClassificationAgent')
    def test_workflow_groups_papers_by_topic(self, mock_class_agent, mock_summary_agent):
        """Test that workflow correctly groups papers by topic."""
        # Setup mocks
        mock_class_instance = Mock()
        mock_class_instance.classify.side_effect = [
            {"topic": "ML", "confidence": 0.9, "reason": "r1"},
            {"topic": "ML", "confidence": 0.8, "reason": "r2"},
            {"topic": "DB", "confidence": 0.9, "reason": "r3"},
        ]
        mock_class_agent.return_value = mock_class_instance

        mock_summary_instance = Mock()
        mock_summary_instance.summarize_topic.return_value = "# Topic\nSummary"
        mock_summary_agent.return_value = mock_summary_instance

        # Create temporary input file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as input_f:
            test_papers = [
                {"id": "p1", "title": "Paper 1", "abstract": "Abstract 1"},
                {"id": "p2", "title": "Paper 2", "abstract": "Abstract 2"},
                {"id": "p3", "title": "Paper 3", "abstract": "Abstract 3"},
            ]
            json.dump(test_papers, input_f)
            input_path = input_f.name

        # Create temporary output file path
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as output_f:
            output_path = output_f.name
            os.unlink(output_path)  # Delete so workflow can create it

        try:
            result = run_workflow(input_path, output_path)

            # Verify structure
            assert result["num_papers"] == 3
            assert len(result["topics"]) == 2  # ML and DB

            # Verify topics are grouped correctly
            ml_topic = next(t for t in result["topics"] if t["topic"] == "ML")
            db_topic = next(t for t in result["topics"] if t["topic"] == "DB")
            assert ml_topic["num_papers"] == 2
            assert db_topic["num_papers"] == 1

            # Verify output file was created
            assert Path(output_path).exists()

        finally:
            if os.path.exists(input_path):
                os.unlink(input_path)
            if os.path.exists(output_path):
                os.unlink(output_path)

