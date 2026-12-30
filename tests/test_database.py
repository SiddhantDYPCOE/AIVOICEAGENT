from datetime import datetime, timezone
from types import SimpleNamespace

from app.database import mongodb_repository as repository


class FakeCollection:
    def __init__(self, inserted_id="fake-id", documents=None):
        self.inserted_id = inserted_id
        self.documents = documents or []
        self.inserted = []

    def insert_one(self, document):
        self.inserted.append(document)
        return SimpleNamespace(inserted_id=self.inserted_id)

    def find(self, query):
        assert query == {"human_handoff": True}
        return FakeCursor(self.documents)


class FakeCursor:
    def __init__(self, documents):
        self.documents = documents

    def sort(self, field, direction):
        assert field == "created_at"
        assert direction == -1
        return self

    def limit(self, count):
        return self.documents[:count]


def test_save_call_transcript_persists_expected_fields(monkeypatch):
    collection = FakeCollection()
    monkeypatch.setattr(repository, "get_collection", lambda name: collection)

    result = repository.save_call_transcript({
        "customer_id": "C101",
        "visit_id": "V101",
        "call_status": "ANSWERED",
        "transcript": [{"speaker": "CUSTOMER", "message": "1"}],
    })

    assert result == "fake-id"
    assert collection.inserted[0]["customer_id"] == "C101"
    assert collection.inserted[0]["visit_id"] == "V101"
    assert collection.inserted[0]["call_status"] == "ANSWERED"
    assert collection.inserted[0]["transcript"][0]["message"] == "1"
    assert isinstance(collection.inserted[0]["created_at"], datetime)


def test_save_extracted_details_persists_extraction_flags(monkeypatch):
    collection = FakeCollection()
    monkeypatch.setattr(repository, "get_collection", lambda name: collection)

    result = repository.save_extracted_details({
        "customer_id": "C102",
        "visit_id": "V102",
        "appliance_problem": "AC not cooling",
        "urgent": True,
        "unclear_details": False,
    })

    assert result == "fake-id"
    saved = collection.inserted[0]
    assert saved["appliance_problem"] == "AC not cooling"
    assert saved["urgent"] is True
    assert saved["unclear_details"] is False


def test_save_agent_decision_persists_handoff_details(monkeypatch):
    collection = FakeCollection()
    monkeypatch.setattr(repository, "get_collection", lambda name: collection)

    repository.save_agent_decision({
        "customer_id": "C103",
        "visit_id": "V103",
        "intent": "CONFIRM",
        "next_action": "HUMAN_HANDOFF",
        "decision_reason": "Potential safety risk",
        "human_handoff": True,
    })

    saved = collection.inserted[0]
    assert saved["next_action"] == "HUMAN_HANDOFF"
    assert saved["human_handoff"] is True
    assert saved["decision_reason"] == "Potential safety risk"


def test_find_human_handoffs_filters_sorts_and_limits(monkeypatch):
    docs = [
        {"human_handoff": True, "visit_id": "V1"},
        {"human_handoff": True, "visit_id": "V2"},
    ]
    collection = FakeCollection(documents=docs)
    monkeypatch.setattr(repository, "get_collection", lambda name: collection)

    result = repository.find_human_handoffs(limit=1)

    assert result == docs[:1]
