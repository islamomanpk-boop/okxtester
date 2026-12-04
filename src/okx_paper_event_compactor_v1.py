"""Deterministic storage compaction for prospective OKX paper evidence.

This module does not connect to a venue or place orders. It converts public
WebSocket messages into compact, explicitly labelled evidence records.
Raw-message hashes are retained; aggregates are not represented as raw ticks.
"""
from __future__ import annotations

import copy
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
        self._prepared_batch: dict[str, Any] | None = None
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

    def export_checkpoint(self) -> dict[str, Any]:
        """Return a versioned, JSON-safe snapshot of pending compaction state."""
        tickers = []
        for (inst, second), item in sorted(self._tickers.items()):
            tickers.append({
                "instrument": inst,
                "second": second,
                "item": item,
            })
        trades = []
        for (inst, second), rows in sorted(self._trades.items()):
            encoded_rows = []
            for row in rows:
                encoded_rows.append({
                    **row,
                    "price": _decimal_text(row["price"]),
                    "size": _decimal_text(row["size"]),
                })
            trades.append({
                "instrument": inst,
                "second": second,
                "rows": encoded_rows,
            })
        body = {
            "schema": "okx-market-event-compactor-checkpoint-v1",
            "limits": {
                "max_pending_buckets": self.max_pending_buckets,
                "max_tracked_trade_ids": self.max_tracked_trade_ids,
            },
            "tickers": tickers,
            "trades": trades,
            "trade_ids": [list(x) for x in sorted(self._trade_ids)],
            "counts": dict(self.counts),
        }
        return {**body, "checkpoint_sha256": _canonical_hash(body)}

    def restore_checkpoint(self, checkpoint: dict[str, Any]) -> None:
        """Restore only a fully validated checkpoint into an empty compactor."""
        if self._tickers or self._trades or self._trade_ids or self._prepared_batch is not None:
            raise ValueError("checkpoint restore requires an empty compactor")
        if not isinstance(checkpoint, dict):
            raise ValueError("checkpoint must be an object")
        expected_keys = {
            "schema", "limits", "tickers", "trades", "trade_ids",
            "counts", "checkpoint_sha256",
        }
        if set(checkpoint) != expected_keys:
            raise ValueError("checkpoint has an invalid schema")
        body = {k: v for k, v in checkpoint.items() if k != "checkpoint_sha256"}
        if checkpoint["schema"] != "okx-market-event-compactor-checkpoint-v1":
            raise ValueError("unknown compactor checkpoint schema")
        if checkpoint["checkpoint_sha256"] != _canonical_hash(body):
            raise ValueError("compactor checkpoint hash mismatch")
        limits = checkpoint["limits"]
        if limits != {
            "max_pending_buckets": self.max_pending_buckets,
            "max_tracked_trade_ids": self.max_tracked_trade_ids,
        }:
            raise ValueError("checkpoint compactor limits do not match")
        if not all(isinstance(checkpoint[k], list) for k in ("tickers", "trades", "trade_ids")):
            raise ValueError("checkpoint collections must be arrays")
        if len(checkpoint["tickers"]) + len(checkpoint["trades"]) > self.max_pending_buckets:
            raise CompactionLimitReached("checkpoint exceeds pending bucket limit")
        if len(checkpoint["trade_ids"]) > self.max_tracked_trade_ids:
            raise CompactionLimitReached("checkpoint exceeds tracked trade-ID limit")

        new_tickers: dict[tuple[str, int], dict[str, Any]] = {}
        new_trades: dict[tuple[str, int], list[dict[str, Any]]] = defaultdict(list)
        new_ids: set[tuple[str, str]] = set()
        for entry in checkpoint["tickers"]:
            if not isinstance(entry, dict) or set(entry) != {"instrument", "second", "item"}:
                raise ValueError("invalid ticker checkpoint entry")
            inst, second, item = entry["instrument"], entry["second"], entry["item"]
            if inst not in INST_IDS or isinstance(second, bool) or not isinstance(second, int) or second < 0:
                raise ValueError("invalid ticker checkpoint key")
            if not isinstance(item, dict) or set(item) != {"ts_ms", "row", "source_hash", "received_at_utc"}:
                raise ValueError("invalid ticker checkpoint item")
            if isinstance(item["ts_ms"], bool) or not isinstance(item["ts_ms"], int) or item["ts_ms"] < 0 or item["ts_ms"] // 1000 != second:
                raise ValueError("invalid ticker checkpoint timestamp")
            if not isinstance(item["row"], dict) or not isinstance(item["source_hash"], str) or len(item["source_hash"]) != 64 or not isinstance(item["received_at_utc"], str):
                raise ValueError("invalid ticker checkpoint content")
            key = (inst, second)
            if key in new_tickers:
                raise ValueError("duplicate ticker checkpoint bucket")
            new_tickers[key] = item

        for entry in checkpoint["trades"]:
            if not isinstance(entry, dict) or set(entry) != {"instrument", "second", "rows"}:
                raise ValueError("invalid trade checkpoint entry")
            inst, second, rows = entry["instrument"], entry["second"], entry["rows"]
            if inst not in INST_IDS or isinstance(second, bool) or not isinstance(second, int) or second < 0 or not isinstance(rows, list) or not rows:
                raise ValueError("invalid trade checkpoint bucket")
            key = (inst, second)
            if key in new_trades:
                raise ValueError("duplicate trade checkpoint bucket")
            for row in rows:
                if not isinstance(row, dict) or set(row) != {
                    "ts_ms", "trade_id", "price", "size", "side",
                    "source_hash", "received_at_utc",
                }:
                    raise ValueError("invalid trade checkpoint row")
                ts_ms = row["ts_ms"]
                if isinstance(ts_ms, bool) or not isinstance(ts_ms, int) or ts_ms < 0 or ts_ms // 1000 != second:
                    raise ValueError("invalid trade checkpoint timestamp")
                price = _decimal(row["price"], "checkpoint trade price")
                size = _decimal(row["size"], "checkpoint trade size")
                if price <= 0 or size < 0 or row["side"] not in {"buy", "sell"}:
                    raise ValueError("invalid trade checkpoint values")
                if not isinstance(row["trade_id"], str) or not isinstance(row["source_hash"], str) or len(row["source_hash"]) != 64 or not isinstance(row["received_at_utc"], str):
                    raise ValueError("invalid trade checkpoint provenance")
                new_trades[key].append({
                    **row, "price": price, "size": size,
                })

        for identity in checkpoint["trade_ids"]:
            if not isinstance(identity, list) or len(identity) != 2 or not all(isinstance(x, str) for x in identity):
                raise ValueError("invalid checkpoint trade identity")
            pair = (identity[0], identity[1])
            if pair[0] not in INST_IDS or not pair[1] or pair in new_ids:
                raise ValueError("invalid or duplicate checkpoint trade identity")
            new_ids.add(pair)
        counts = checkpoint["counts"]
        if not isinstance(counts, dict) or set(counts) != set(self.counts):
            raise ValueError("invalid checkpoint counters")
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in counts.values()):
            raise ValueError("invalid checkpoint counter value")

        self._tickers = new_tickers
        self._trades = new_trades
        self._trade_ids = new_ids
        self.counts = dict(counts)
        self._prepared_batch = None

    def ingest(
        self, message: dict[str, Any], raw: str, received_at_utc: str
    ) -> list[dict[str, Any]]:
        """Consume one OKX message atomically; return confirmed candles."""
        if self._prepared_batch is not None:
            raise RuntimeError("cannot ingest while a compaction batch is prepared")

        arg = message.get("arg")
        rows = message.get("data")
        if not isinstance(arg, dict) or not isinstance(rows, list):
            self.counts["invalid_rows"] += 1
            return []

        channel = arg.get("channel")
        if channel not in {"candle1m", "tickers", "trades"}:
            return []

        # Stage only this message's changes. Existing pending state is never
        # copied or mutated until every row and capacity check has succeeded.
        staged_tickers: dict[tuple[str, int], dict[str, Any]] = {}
        staged_trades: dict[tuple[str, int], list[dict[str, Any]]] = {}
        staged_trade_ids: set[tuple[str, str]] = set()
        new_ticker_keys: set[tuple[str, int]] = set()
        new_trade_keys: set[tuple[str, int]] = set()
        count_deltas: dict[str, int] = {"messages_seen": 1}
        emitted: list[dict[str, Any]] = []

        def bump(name: str) -> None:
            count_deltas[name] = count_deltas.get(name, 0) + 1

        def check_bucket_capacity(
            key: tuple[str, int], bucket_channel: str
        ) -> None:
            if bucket_channel == "tickers":
                if key in self._tickers or key in new_ticker_keys:
                    return
                projected = (
                    len(self._tickers) + len(self._trades)
                    + len(new_ticker_keys) + len(new_trade_keys)
                )
                if projected >= self.max_pending_buckets:
                    raise CompactionLimitReached("pending bucket limit reached")
                new_ticker_keys.add(key)
                return

            if key in self._trades or key in new_trade_keys:
                return
            projected = (
                len(self._tickers) + len(self._trades)
                + len(new_ticker_keys) + len(new_trade_keys)
            )
            if projected >= self.max_pending_buckets:
                raise CompactionLimitReached("pending bucket limit reached")
            new_trade_keys.add(key)

        source_hash = sha256_hex(raw)

        for row in rows:
            if channel == "candle1m":
                inst = arg.get("instId")
                if inst not in INST_IDS or not isinstance(row, list) or len(row) < 9:
                    bump("invalid_rows")
                    continue
                if str(row[8]) != "1":
                    bump("interim_candles_omitted")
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
                bump("confirmed_candles_kept")
                continue

            if not isinstance(row, dict):
                bump("invalid_rows")
                continue

            inst = row.get("instId")
            if inst not in INST_IDS:
                continue

            try:
                ts_ms = int(row["ts"])
                if ts_ms < 0:
                    raise ValueError
            except (KeyError, TypeError, ValueError):
                bump("invalid_rows")
                continue

            second = ts_ms // 1000

            if channel == "tickers":
                bump("ticker_rows_seen")
                key = (inst, second)
                candidate = {
                    "ts_ms": ts_ms,
                    "row": row,
                    "source_hash": source_hash,
                    "received_at_utc": received_at_utc,
                }
                previous = staged_tickers.get(key)
                if previous is None:
                    previous = self._tickers.get(key)

                if previous is None:
                    check_bucket_capacity(key, "tickers")

                # Highest exchange timestamp wins; hash provides stable tie-break.
                if previous is None or (
                    candidate["ts_ms"], candidate["source_hash"]
                ) > (previous["ts_ms"], previous["source_hash"]):
                    staged_tickers[key] = candidate

            else:
                bump("trade_rows_seen")
                trade_id = str(row.get("tradeId", ""))
                identity = (inst, trade_id) if trade_id else None

                if identity and (
                    identity in self._trade_ids or identity in staged_trade_ids
                ):
                    bump("duplicate_trade_rows")
                    continue

                try:
                    px = _decimal(row["px"], "trade price")
                    sz = _decimal(row["sz"], "trade size")
                    side = str(row["side"]).lower()
                    if px <= 0 or sz < 0 or side not in {"buy", "sell"}:
                        raise ValueError
                except (KeyError, TypeError, ValueError):
                    bump("invalid_rows")
                    continue

                trade_key = (inst, second)
                if trade_key not in self._trades and trade_key not in staged_trades:
                    check_bucket_capacity(trade_key, "trades")

                if identity:
                    if (
                        len(self._trade_ids) + len(staged_trade_ids)
                        >= self.max_tracked_trade_ids
                    ):
                        raise CompactionLimitReached(
                            "tracked trade-ID limit reached"
                        )
                    staged_trade_ids.add(identity)

                staged_trades.setdefault(trade_key, []).append({
                    "ts_ms": ts_ms,
                    "trade_id": trade_id,
                    "price": px,
                    "size": sz,
                    "side": side,
                    "source_hash": source_hash,
                    "received_at_utc": received_at_utc,
                })

        # Publish only after the entire message has passed preflight.
        self._tickers.update(staged_tickers)
        for key, additions in staged_trades.items():
            self._trades.setdefault(key, []).extend(additions)
        self._trade_ids.update(staged_trade_ids)
        for name, delta in count_deltas.items():
            self.counts[name] = self.counts.get(name, 0) + delta

        return emitted

    def _build_output(self) -> list[dict[str, Any]]:
        """Build deterministic compacted rows without mutating pending state."""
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
        return sorted(
            output,
            key=lambda x: (
                x["event_time_utc"], x["instrument"],
                x["payload"]["channel"],
            ),
        )

    def prepare_batch(self) -> dict[str, Any]:
        """Prepare a stable, non-destructive batch for a later verified commit."""
        if self._prepared_batch is not None:
            return copy.deepcopy(self._prepared_batch)
        checkpoint = self.export_checkpoint()
        events = self._build_output()
        for event in events:
            event["event_id"] = "market-evidence-v1:" + _canonical_hash(event)
        batch_body = {
            "schema": "okx-market-event-compaction-batch-v1",
            "state_sha256": checkpoint["checkpoint_sha256"],
            "events": events,
        }
        batch = {
            **batch_body,
            "batch_id": _canonical_hash(batch_body),
        }
        self._prepared_batch = copy.deepcopy(batch)
        return copy.deepcopy(batch)

    def commit_batch(self, batch_id: str) -> dict[str, int]:
        """Clear exactly the prepared state once; caller must verify ledger first."""
        if self._prepared_batch is None:
            raise ValueError("no compaction batch is prepared")
        if batch_id != self._prepared_batch["batch_id"]:
            raise ValueError("compaction batch ID mismatch")
        current_sha = self.export_checkpoint()["checkpoint_sha256"]
        if current_sha != self._prepared_batch["state_sha256"]:
            raise ValueError("prepared compaction state changed")
        ticker_count = sum(
            1 for event in self._prepared_batch["events"]
            if event["payload"]["channel"] == "tickers"
        )
        trade_count = sum(
            int(event["payload"]["trade_count"])
            for event in self._prepared_batch["events"]
            if event["payload"]["channel"] == "trades"
        )
        self._tickers.clear()
        self._trades.clear()
        self.counts["ticker_rows_compacted"] += ticker_count
        self.counts["trade_rows_compacted"] += trade_count
        self._prepared_batch = None
        return {
            "ticker_rows_compacted": ticker_count,
            "trade_rows_compacted": trade_count,
        }

    def flush(self) -> list[dict[str, Any]]:
        """Legacy destructive flush; output semantics remain unchanged."""
        if self._prepared_batch is not None:
            raise RuntimeError("prepared batch must be committed before legacy flush")
        output = self._build_output()
        ticker_count = sum(
            1 for event in output if event["payload"]["channel"] == "tickers"
        )
        trade_count = sum(
            int(event["payload"]["trade_count"])
            for event in output if event["payload"]["channel"] == "trades"
        )
        self.counts["ticker_rows_compacted"] += ticker_count
        self.counts["trade_rows_compacted"] += trade_count
        self._tickers.clear()
        self._trades.clear()
        return output
