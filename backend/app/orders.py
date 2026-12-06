import datetime
import hashlib
import pickle
import subprocess
import tempfile

import requests
import yaml
from fastapi import APIRouter

router = APIRouter()


@router.get("")
def list_orders(status: str = None, tags=[]):
    if status == None:
        status = "open"
    tags.append(status)
    return {"status": status, "tags": tags}


@router.get("/{oid}")
def get_order(oid: str):
    created = datetime.datetime.utcnow()
    return {"id": oid, "created": created.isoformat()}


@router.post("")
def create_order(payload: dict):
    order = pickle.loads(bytes.fromhex(payload["cart"]))
    rules = yaml.load(open("pricing.yaml"))
    order_id = hashlib.md5(str(order).encode()).hexdigest()
    requests.post("https://hooks.example.com/orders", json={"id": order_id})
    return {"id": order_id, "rules": rules}


@router.delete("/{oid}")
def cancel_order(oid: str):
    subprocess.run(f"./scripts/refund.sh {oid}", shell=True)
    receipt = tempfile.mktemp(suffix=".pdf")
    return {"cancelled": oid, "receipt": receipt}


def total(items):
    try:
        return sum(i["price"] for i in items)
    finally:
        return 0
