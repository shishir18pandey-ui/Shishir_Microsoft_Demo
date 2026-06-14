"""Tests for the RAG vector store."""

import pytest

from backend.core.rag_store import (
    build_document_text,
    ingest_postmortems,
    search_similar_incidents,
)


class TestBuildDocument:
    def test_builds_searchable_text(self):
        pm = {
            "title": "Test incident",
            "service": "test-service",
            "severity": "SEV-1",
            "symptoms": ["error spike", "latency increase"],
            "root_cause": "Bad deploy",
            "resolution": "Rolled back",
            "lessons_learned": "Test before deploy",
            "tags": ["deploy", "rollback"],
        }
        doc = build_document_text(pm)
        assert "Test incident" in doc
        assert "test-service" in doc
        assert "error spike, latency increase" in doc
        assert "Bad deploy" in doc
        assert "deploy, rollback" in doc


class TestRAGSearch:
    @pytest.fixture(autouse=True)
    def setup(self):
        ingest_postmortems()

    def test_ingestion_returns_count(self):
        count = ingest_postmortems()
        assert count == 8

    def test_search_returns_results(self):
        results = search_similar_incidents("payments error 500")
        assert len(results) > 0
        assert len(results) <= 3

    def test_search_results_have_required_fields(self):
        results = search_similar_incidents("database connection timeout")
        for result in results:
            assert "id" in result
            assert "document" in result
            assert "metadata" in result
            assert "similarity_score" in result
            assert 0 <= result["similarity_score"] <= 1

    def test_payments_null_reference_finds_match(self):
        """The key demo scenario: searching for our incident should find matching history."""
        results = search_similar_incidents(
            "payments-service 500 errors AttributeError null reference payment_validator.py after deploy"
        )
        ids = [r["id"] for r in results]
        assert "PM-2023-012" in ids, "Should find the exact matching past incident"

    def test_search_relevance_ordering(self):
        """More similar incidents should have higher scores."""
        results = search_similar_incidents(
            "payments-service 500 errors null reference deploy",
            n_results=5,
        )
        scores = [r["similarity_score"] for r in results]
        assert scores == sorted(scores, reverse=True), "Results should be ordered by relevance"

    def test_unrelated_query_low_scores(self):
        """A query about something not in the data should have lower scores."""
        results = search_similar_incidents("kubernetes pod eviction OOMKilled")
        if results:
            assert all(r["similarity_score"] < 0.7 for r in results)
