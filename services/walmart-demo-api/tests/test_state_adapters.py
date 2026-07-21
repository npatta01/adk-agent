import asyncio
import hashlib

import pytest

from walmart_demo.adapters.firestore import FirestoreCacheStore, FirestoreQuotaStore
from walmart_demo.adapters.memory import MemoryStateStore
from walmart_demo.errors import QuotaExhausted
from walmart_demo.ports import QuotaState


async def reserve_or_false(store: MemoryStateStore) -> bool:
    try:
        await store.reserve()
    except QuotaExhausted:
        return False
    return True


async def test_memory_quota_never_exceeds_limit_under_concurrency():
    store = MemoryStateStore(limit=3)

    results = await asyncio.gather(*(reserve_or_false(store) for _ in range(10)))

    assert sum(results) == 3
    assert (await store.read()).used == 3


async def test_memory_quota_rejects_reservations_at_limit():
    store = MemoryStateStore(limit=1)
    await store.reserve()

    with pytest.raises(QuotaExhausted):
        await store.reserve()


async def test_memory_quota_caps_direct_configuration_at_absolute_ceiling():
    store = MemoryStateStore(limit=10_000)

    for _ in range(1_000):
        await store.reserve()
    with pytest.raises(QuotaExhausted):
        await store.reserve()

    assert await store.read() == QuotaState(limit=1_000, used=1_000)


async def test_cache_is_permanent_until_replaced():
    store = MemoryStateStore(limit=100)
    key = "walmart:product:1"
    first = {"product_id": "1"}
    replacement = {"product_id": "1", "name": "Replacement"}

    assert await store.get(key) is None
    await store.put(key, "product", first)
    assert await store.get(key) == first
    await store.put(key, "product", replacement)
    assert await store.get(key) == replacement


async def test_memory_cache_isolated_from_mutation_after_put():
    store = MemoryStateStore(limit=100)
    response = {"product": {"name": "Original"}}
    await store.put("walmart:product:1", "product", response)

    response["product"]["name"] = "Mutated"

    assert await store.get("walmart:product:1") == {
        "product": {"name": "Original"}
    }


async def test_memory_cache_isolated_from_mutation_after_get():
    store = MemoryStateStore(limit=100)
    key = "walmart:product:1"
    await store.put(key, "product", {"product": {"name": "Original"}})

    cached = await store.get(key)
    assert cached is not None
    cached["product"]["name"] = "Mutated"

    assert await store.get(key) == {"product": {"name": "Original"}}


class FakeSnapshot:
    def __init__(self, data: dict | None) -> None:
        self.exists = data is not None
        self._data = data

    def to_dict(self) -> dict | None:
        return self._data


class FakeDocument:
    def __init__(self, document_id: str, data: dict | None = None) -> None:
        self.id = document_id
        self.data = data

    async def get(self, transaction=None) -> FakeSnapshot:
        del transaction
        return FakeSnapshot(self.data)

    async def set(self, data: dict) -> None:
        self.data = data


class FakeCollection:
    def __init__(self) -> None:
        self.documents: dict[str, FakeDocument] = {}

    def document(self, document_id: str) -> FakeDocument:
        return self.documents.setdefault(document_id, FakeDocument(document_id))


class FakeTransaction:
    def set(self, document: FakeDocument, data: dict) -> None:
        document.data = data

    def update(self, document: FakeDocument, updates: dict) -> None:
        assert document.data is not None
        document.data.update(updates)


class FakeFirestoreClient:
    def __init__(self) -> None:
        self.collections: dict[str, FakeCollection] = {}
        self.last_transaction: FakeTransaction | None = None

    def collection(self, name: str) -> FakeCollection:
        return self.collections.setdefault(name, FakeCollection())

    def transaction(self) -> FakeTransaction:
        self.last_transaction = FakeTransaction()
        return self.last_transaction


def direct_transactional(function):
    return function


async def test_firestore_cache_hashes_key_and_stores_required_fields():
    client = FakeFirestoreClient()
    store = FirestoreCacheStore(client, source="bright_data")
    key = "walmart:product:1"
    response = {"product_id": "1"}

    await store.put(key, "product", response)

    document_id = hashlib.sha256(key.encode("utf-8")).hexdigest()
    document = client.collection("cache_entries").documents[document_id]
    assert document.data is not None
    assert document.data["kind"] == "product"
    assert document.data["canonical_key"] == key
    assert document.data["source"] == "bright_data"
    assert document.data["clean_response"] == response
    assert "created_at" in document.data
    assert await store.get(key) == response


async def test_firestore_cache_miss_returns_none():
    store = FirestoreCacheStore(FakeFirestoreClient())

    assert await store.get("missing") is None


async def test_firestore_quota_transaction_creates_then_increments_state():
    client = FakeFirestoreClient()
    store = FirestoreQuotaStore(
        client, limit=2, transactional=direct_transactional
    )

    assert (await store.read()).used == 0
    assert (await store.reserve()).used == 1
    state = await store.reserve()

    assert state.limit == 2
    assert state.used == 2
    quota_document = client.collection("service_state").document(
        "bright_data_quota"
    )
    assert quota_document.data == {"limit": 2, "used": 2}


async def test_firestore_quota_transaction_rejects_at_limit():
    client = FakeFirestoreClient()
    client.collection("service_state").document("bright_data_quota").data = {
        "limit": 1,
        "used": 1,
    }
    store = FirestoreQuotaStore(
        client, limit=1, transactional=direct_transactional
    )

    with pytest.raises(QuotaExhausted):
        await store.reserve()

    assert (await store.read()).used == 1


async def test_firestore_quota_caps_config_and_persisted_limit_at_1000():
    client = FakeFirestoreClient()
    client.collection("service_state").document("bright_data_quota").data = {
        "limit": 5_000,
        "used": 999,
    }
    store = FirestoreQuotaStore(
        client, limit=5_000, transactional=direct_transactional
    )

    assert await store.reserve() == QuotaState(limit=1_000, used=1_000)
    with pytest.raises(QuotaExhausted):
        await store.reserve()
    assert await store.read() == QuotaState(limit=1_000, used=1_000)


@pytest.mark.parametrize(
    "persisted",
    [
        {"limit": "not-an-integer", "used": 0},
        {"limit": 100, "used": "not-an-integer"},
        {"limit": -1, "used": 0},
        {"limit": 100, "used": -1},
        {"limit": True, "used": 0},
    ],
)
async def test_firestore_quota_invalid_persisted_state_fails_closed(persisted):
    client = FakeFirestoreClient()
    client.collection("service_state").document("bright_data_quota").data = persisted
    store = FirestoreQuotaStore(
        client, limit=100, transactional=direct_transactional
    )

    with pytest.raises(QuotaExhausted):
        await store.reserve()
    assert (await store.read()).remaining == 0
