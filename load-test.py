#!/usr/bin/env python3
"""
QuizFlow Load Tester
Generates concurrent requests to demonstrate auto-scaling.

Usage:
    python load-test.py --url http://localhost:9090 --workers 10 --duration 60

For Docker Compose:  http://localhost:9090
For Kubernetes:      http://localhost:8080 (via port-forward)
For Local Flask:     http://localhost:5000
"""

import argparse
import concurrent.futures
import json
import random
import sys
import time
from urllib.request import urlopen, Request
from urllib.error import URLError


def call_endpoint(url: str, endpoint: str, method="GET", data=None):
    """Make a single HTTP request."""
    full_url = f"{url.rstrip('/')}/{endpoint.lstrip('/')}"
    try:
        if method == "POST" and data:
            req = Request(
                full_url,
                data=json.dumps(data).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
        else:
            req = Request(full_url, method=method)

        with urlopen(req, timeout=15) as resp:
            body = resp.read().decode()
            return json.loads(body) if body else {}
    except URLError as e:
        return {"error": str(e.reason)}
    except Exception as e:
        return {"error": str(e)}


def worker_task(url: str, worker_id: int, duration: int, intensity: float):
    """Each worker continuously hits endpoints for the given duration."""
    endpoints = ["health", "metrics", "api/leaderboard"]
    end_time = time.time() + duration
    stats = {"requests": 0, "errors": 0, "latency_ms": []}

    print(f"[Worker {worker_id}] Started – duration {duration}s")

    while time.time() < end_time:
        # Occasionally hit the CPU-intensive simulate-load endpoint
        if random.random() < intensity:
            t0 = time.time()
            result = call_endpoint(
                url,
                "simulate-load",
                method="POST",
                data={
                    "duration_seconds": random.randint(3, 8),
                    "intensity": random.uniform(0.3, 0.8),
                },
            )
            elapsed = (time.time() - t0) * 1000
        else:
            ep = random.choice(endpoints)
            t0 = time.time()
            result = call_endpoint(url, ep)
            elapsed = (time.time() - t0) * 1000

        stats["requests"] += 1
        stats["latency_ms"].append(elapsed)
        if "error" in result:
            stats["errors"] += 1

        # Small delay between requests to avoid overwhelming
        time.sleep(random.uniform(0.05, 0.3))

    avg_latency = sum(stats["latency_ms"]) / len(stats["latency_ms"]) if stats["latency_ms"] else 0
    print(
        f"[Worker {worker_id}] Finished – {stats['requests']} requests, "
        f"{stats['errors']} errors, avg latency {avg_latency:.1f}ms"
    )
    return stats


def main():
    parser = argparse.ArgumentParser(description="QuizFlow Load Tester")
    parser.add_argument("--url", default="http://localhost:9090", help="Base URL")
    parser.add_argument("--workers", type=int, default=5, help="Concurrent workers")
    parser.add_argument("--duration", type=int, default=60, help="Test duration in seconds")
    parser.add_argument("--intensity", type=float, default=0.3, help="Probability of CPU-intensive requests (0.0–1.0)")
    args = parser.parse_args()

    print("=" * 60)
    print("QuizFlow Load Tester")
    print("=" * 60)
    print(f"Target URL:   {args.url}")
    print(f"Workers:      {args.workers}")
    print(f"Duration:     {args.duration}s")
    print(f"CPU intensity:{args.intensity}")
    print("=" * 60)

    # Quick connectivity check
    print("\n[Check] Testing connectivity...")
    health = call_endpoint(args.url, "health")
    if "error" in health:
        print(f"ERROR: Cannot reach {args.url}/health – {health['error']}")
        sys.exit(1)
    print(f"[Check] OK – instance: {health.get('instance', 'unknown')}")

    # Run load test
    start = time.time()
    all_stats = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [
            executor.submit(worker_task, args.url, i, args.duration, args.intensity)
            for i in range(args.workers)
        ]
        for future in concurrent.futures.as_completed(futures):
            all_stats.append(future.result())

    elapsed = time.time() - start

    # Summary
    total_requests = sum(s["requests"] for s in all_stats)
    total_errors = sum(s["errors"] for s in all_stats)
    all_latencies = [lat for s in all_stats for lat in s["latency_ms"]]
    avg_latency = sum(all_latencies) / len(all_latencies) if all_latencies else 0
    rps = total_requests / elapsed if elapsed > 0 else 0

    print("\n" + "=" * 60)
    print("RESULTS")
    print("=" * 60)
    print(f"Total requests:  {total_requests}")
    print(f"Total errors:    {total_errors}")
    print(f"Avg latency:     {avg_latency:.1f} ms")
    print(f"Effective RPS:   {rps:.1f}")
    print(f"Wall-clock time: {elapsed:.1f}s")
    print("=" * 60)


if __name__ == "__main__":
    main()

