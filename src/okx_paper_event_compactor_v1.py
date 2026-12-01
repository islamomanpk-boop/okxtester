"""Deterministic storage compaction for prospective OKX paper evidence.

This module does not connect to a venue or place orders. It converts public
WebSocket messages into compact, explicitly labelled evidence records.
Raw-message hashes are retained; aggregates are not represented as raw ticks.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from typing import Any

from okx_paper_market_capture_v1 import (
    INST_IDS,
    _timestamp_from_ms,
    sha256_hex,
)

def _canonical_hash(value: Any) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _decimal(value: Any, field: str) -> Decimal:
    try:
        result = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"invalid {field}") from exc
    if not result.is_finite():
        raise ValueError(f"invalid {field}")
    return result


def _decimal_text(value: Decimal) -> str:
    return format(value, "f")


class CompactionLimitReached(RuntimeError):
    """Raised rather than silently dropping data when memory bounds are reached."""


class MarketEventCompactor:
    """Buffer ticker/trade events into deterministic one-second evidence.

    Call ingest() for each decoded market message, then flush() at a bounded
    capture boundary. The caller should record returned events in arrival
    order or sort them by event_time_utc and event_type before appending.
    """

    def __init__(
        self, *, max_pending_buckets: int = 50_000,
        max_tracked_trade_ids: int = 250_000,
    ) -> None:
        if max_pending_buckets < 1 or max_tracked_trade_ids < 1:
            raise ValueError("compactor limits must be positive")
        self.max_pending_buckets = max_pending_buckets
        self.max_tracked_trade_ids = max_tracked_trade_ids
        self._tickers: dict[tuple[str, int], dict[str, Any]] = {}
        self._trades: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
        self._trade_ids: set[tuple[str, str]] = set()
        self.counts = {
            "messages_seen": 0,
            "ticker_rows_seen": 0,
            "ticker_rows_compacted": 0,
            "trade_rows_seen": 0,
            "trade_rows_compacted": 0,
            "duplicate_trade_rows": 0,
            "confirmed_candles_kept": 0,
            "interim_candles_omitted": 0,
            "invalid_rows": 0,
        }

    def ingest(
        self, message: dict[str, Any], raw: str, received_at_utc: str
    ) -> list[dict[str, Any]]:
        """Consume one OKX message; return confirmed candles immediately."""
        arg = message.get("arg")
        rows = message.get("data")
        if not isinstance(arg, dict) or not isinstance(rows, list):
            self.counts["invalid_rows"] += 1
            return []
        channel = arg.get("channel")
        if channel not in {"candle1m", "tickers", "trades"}:
            return []
        self.counts["messages_seen"] += 1
        source_hash = sha256_hex(raw)
        emitted: list[dict[str, Any]] = []

        for row in rows:
            if channel == "candle1m":
                inst = arg.get("instId")
                if inst not in INST_IDS or not isinstance(row, list) or len(row) < 9:
                    self.counts["invalid_rows"] += 1
                    continue
                if str(row[8]) != "1":
                    self.counts["interim_candles_omitted"] += 1
                    continue
                ts = str(row[0])
                emitted.append({
                    "event_type": "market_candle",
                    "instrument": inst,
                    "event_time_utc": _timestamp_from_ms(ts) or received_at_utc,
                    "received_at_utc": received_at_utc,
                    "payload": {
                        "channel": "candle1m",
                        "bar_open_ts_ms": ts,
                        "candle_row": row,
                        "confirmed": True,
                        "confirmation_flag": "1",
                        "source_message_sha256": source_hash,
                        "evidence_representation": "confirmed_exchange_candle",
                    },
                })
                self.counts["confirmed_candles_kept"] += 1
                continue

            if not isinstance(row, dict):
                self.counts["invalid_rows"] += 1
                continue
            inst = row.get("instId")
            if inst not in INST_IDS:
                continue
            try:
                ts_ms = int(row["ts"])
                if ts_ms < 0:
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                self.counts["invalid_rows"] += 1
                continue
            second = ts_ms // 1000
            if channel == "tickers":
                self.counts["ticker_rows_seen"] += 1
                key = (inst, second)
                candidate = {
                    "ts_ms": ts_ms,
                    "row": row,
                    "source_hash": source_hash,
                    "received_at_utc": received_at_utc,
                }
                previous = self._tickers.get(key)
                if previous is None and (
                    len(self._tickers) + len(self._trades)
                    >= self.max_pending_buckets
                ):
                    raise CompactionLimitReached("pending bucket limit reached")
                # Highest exchange timestamp wins; hash provides stable tie-break.
                if previous is None or (
                    candidate["ts_ms"], candidate["source_hash"]
                ) > (previous["ts_ms"], previous["source_hash"]):
                    self._tickers[key] = candidate
            else:
                self.counts["trade_rows_seen"] += 1
                trade_id = str(row.get("tradeId", ""))
                identity = (inst, trade_id) if trade_id else None
                if identity and identity in self._trade_ids:
                    self.counts["duplicate_trade_rows"] += 1
                    continue
                try:
                    px = _decimal(row["px"], "trade price")
                    sz = _decimal(row["sz"], "trade size")
                    side = str(row["side"]).lower()
                    if px <= 0 or sz < 0 or side not in {"buy", "sell"}:
                        raise ValueError
                except (KeyError, TypeError, ValueError):
                    self.counts["invalid_rows"] += 1
                    continue
                if identity:
                    if len(self._trade_ids) >= self.max_tracked_trade_ids:
                        raise CompactionLimitReached("tracked trade-ID limit reached")
                    self._trade_ids.add(identity)
                trade_key = (inst, second)
                if trade_key not in self._trades and (
                    len(self._tickers) + len(self._trades)
                    >= self.max_pending_buckets
                ):
                    raise CompactionLimitReached("pending bucket limit reached")
                self._trades[trade_key].append({
                    "ts_ms": ts_ms,
                    "trade_id": trade_id,
                    "price": px,
                    "size": sz,
                    "side": side,
                    "source_hash": source_hash,
                    "received_at_utc": received_at_utc,
                })
        return emitted

    def flush(self) -> list[dict[str, Any]]:
        """Emit all buffered one-second buckets in deterministic order."""
        output: list[dict[str, Any]] = []
        for (inst, second), item in sorted(self._tickers.items()):
            row = item["row"]
            output.append({
                "event_type": "market_snapshot",
                "instrument": inst,
                "event_time_utc": _timestamp_from_ms(item["ts_ms"]) or item["received_at_utc"],
                "received_at_utc": item["received_at_utc"],
                "payload": {
                    "channel": "tickers",
                    "bucket_start_ts_ms": second * 1000,
                    "data": row,
                    "source_message_sha256": item["source_hash"],
                    "source_rows_compacted": 1,
                    "evidence_representation": "latest_ticker_per_instrument_second",
                },
            })
            self.counts["ticker_rows_compacted"] += 1

        for (inst, second), rows in sorted(self._trades.items()):
            ordered = sorted(
                rows,
                key=lambda x: (x["ts_ms"], x["trade_id"], x["source_hash"]),
            )
            total_size = sum(x["size"] for x in ordered)
            notional = sum(x["price"] * x["size"] for x in ordered)
            buy = [x for x in ordered if x["side"] == "buy"]
            sell = [x for x in ordered if x["side"] == "sell"]
            source_hashes = [x["source_hash"] for x in ordered]
            first, last = ordered[0], ordered[-1]
            payload = {
                "channel": "trades",
                "bucket_start_ts_ms": second * 1000,
                "bucket_end_ts_ms": second * 1000 + 999,
                "trade_count": len(ordered),
                "buy_count": len(buy),
                "sell_count": len(sell),
                "buy_size": _decimal_text(sum((x["size"] for x in buy), Decimal("0"))),
                "sell_size": _decimal_text(sum((x["size"] for x in sell), Decimal("0"))),
                "total_size": _decimal_text(total_size),
                "vwap": _decimal_text(notional / total_size) if total_size else None,
                "high_price": _decimal_text(max(x["price"] for x in ordered)),
                "low_price": _decimal_text(min(x["price"] for x in ordered)),
                "first_trade_price": _decimal_text(first["price"]),
                "last_trade_price": _decimal_text(last["price"]),
                "first_trade_ts_ms": first["ts_ms"],
                "last_trade_ts_ms": last["ts_ms"],
                "source_message_hashes_ordered": source_hashes,
                "source_hashes_sha256": _canonical_hash(source_hashes),
                "evidence_representation": "deterministic_one_second_trade_aggregate",
                "raw_tick_level_data_retained": False,
            }
            output.append({
                "event_type": "market_snapshot",
                "instrument": inst,
                "event_time_utc": _timestamp_from_ms(last["ts_ms"]) or "1970-01-01T00:00:00.000Z",
                "received_at_utc": last["received_at_utc"],
                "payload": payload,
            })
            self.counts["trade_rows_compacted"] += len(ordered)

        self._tickers.clear()
        self._trades.clear()
        return sorted(
            output,
            key=lambda x: (
                x["event_time_utc"], x["instrument"],
                x["payload"]["channel"],
            ),
        )
