"""Simple async load tester using aiohttp.

Run from project root with the virtualenv active. Example:

    pip install aiohttp
    python shop/tests/load/simple_aio_load.py --concurrency 50 --duration 30 --include-posts

This will run for ~30 seconds with 50 concurrent workers hitting a set of endpoints.
Use --include-posts to enable POSTs for /login/ and /checkout/ to exercise database-backed flows.
"""
import argparse
import asyncio
import random
import time
from statistics import mean

import aiohttp

# Configure endpoints and behaviour here
BASE = 'http://127.0.0.1:8000'
GET_ENDPOINTS = [
    ('GET', '/'),
    ('GET', '/catalogo/'),
    ('GET', '/carrito/'),
    ('GET', '/admin/'),
]

POST_ENDPOINTS = [
    ('POST', '/login/'),
    ('POST', '/checkout/'),
]


async def worker(name, session, end_time, stats, include_posts):
    while time.time() < end_time:
        # Randomly choose GET or POST if posts enabled
        if include_posts and random.random() < 0.2:
            method, path = random.choice(POST_ENDPOINTS)
        else:
            method, path = random.choice(GET_ENDPOINTS)

        url = BASE + path
        start = time.time()
        try:
            if method == 'GET':
                async with session.get(url) as resp:
                    await resp.read()
                    latency = (time.time() - start) * 1000
                    stats['latencies'].append(latency)
                    stats['total'] += 1
                    if resp.status >= 400:
                        stats['errors'] += 1
            else:
                # Simple POST payloads for login/checkout (keep safe/test credentials)
                data = {}
                if path == '/login/':
                    data = {'username': 'ana', 'password': '12345'}
                elif path == '/checkout/':
                    data = {'direccion': 'Calle Test 123', 'ciudad': 'Ciudad Test', 'codigo_postal': '12345'}
                async with session.post(url, data=data) as resp:
                    await resp.read()
                    latency = (time.time() - start) * 1000
                    stats['latencies'].append(latency)
                    stats['total'] += 1
                    if resp.status >= 400:
                        stats['errors'] += 1
        except Exception:
            stats['errors'] += 1
        # small randomized think time
        await asyncio.sleep(random.random() * 0.2)


async def run(concurrency, duration, include_posts):
    timeout = aiohttp.ClientTimeout(total=30)
    stats = {'latencies': [], 'total': 0, 'errors': 0}
    end_time = time.time() + duration
    connector = aiohttp.TCPConnector(limit=0)
    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        tasks = [asyncio.create_task(worker(f'w{i}', session, end_time, stats, include_posts)) for i in range(concurrency)]
        await asyncio.gather(*tasks)

    # summary
    total = stats['total']
    errors = stats['errors']
    lat = stats['latencies']
    print('\n=== Load test summary ===')
    print(f'Total requests: {total}')
    print(f'Errors: {errors}')
    if lat:
        print(f'Latency ms: avg={mean(lat):.1f} p50={percentile(lat,50):.1f} p90={percentile(lat,90):.1f} p99={percentile(lat,99):.1f}')


def percentile(data, p):
    if not data:
        return 0
    data_sorted = sorted(data)
    k = (len(data_sorted)-1) * (p/100)
    f = int(k)
    c = min(f+1, len(data_sorted)-1)
    if f == c:
        return data_sorted[int(k)]
    d0 = data_sorted[f] * (c - k)
    d1 = data_sorted[c] * (k - f)
    return d0 + d1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--concurrency', '-c', type=int, default=20)
    parser.add_argument('--duration', '-d', type=int, default=15, help='seconds')
    parser.add_argument('--include-posts', action='store_true', help='Include POST requests (login, checkout)')
    args = parser.parse_args()
    print(f'Starting load test: concurrency={args.concurrency}, duration={args.duration}s, include_posts={args.include_posts}, base={BASE}')
    asyncio.run(run(args.concurrency, args.duration, args.include_posts))


if __name__ == '__main__':
    main()
