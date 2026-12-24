import http from 'k6/http';
import { check, group, sleep } from 'k6';

/**
 * k6 Load Test — Models expected steady-state peak traffic with ramp-up and ramp-down.
 * Never target production without written authorization.
 *
 * Run:
 *   BASE_URL=https://staging.example.com k6 run non_functional/load/k6_load.js
 *   BASE_URL=https://staging.example.com PEAK_VUS=100 k6 run non_functional/load/k6_load.js
 */
const PEAK_VUS = Number(__ENV.PEAK_VUS || 50);
const BASE_URL = (__ENV.BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const HEALTH_PATH = __ENV.HEALTH_PATH || '/api/v1/health';
const LIST_PATH = __ENV.LIST_PATH || '/api/v1/items';
const AUTH_TOKEN = __ENV.AUTH_TOKEN || '';

export const options = {
  stages: [
    { duration: '2m', target: PEAK_VUS },  // Ramp up to normal peak
    { duration: '5m', target: PEAK_VUS },  // Hold steady-state load
    { duration: '2m', target: 0 },         // Graceful ramp down
  ],
  thresholds: {
    http_req_failed: ['rate<0.01'],        // < 1% errors
    http_req_duration: ['p(95)<600', 'p(99)<1200'],
    checks: ['rate>0.99'],
  },
  tags: {
    test_type: 'load',
  },
};

function buildHeaders() {
  const headers = { Accept: 'application/json' };
  if (AUTH_TOKEN) {
    headers.Authorization = `Bearer ${AUTH_TOKEN}`;
  }
  return headers;
}

export default function () {
  const params = { headers: buildHeaders() };

  group('health_check', () => {
    const res = http.get(`${BASE_URL}${HEALTH_PATH}`, {
      ...params,
      tags: { name: 'GET health' },
    });
    check(res, { 'health status 200': (r) => r.status === 200 });
  });

  group('read_workload', () => {
    const res = http.get(`${BASE_URL}${LIST_PATH}`, {
      ...params,
      tags: { name: 'GET list' },
    });
    check(res, {
      'read status is 200 or 401': (r) => r.status === 200 || r.status === 401,
      'read latency < 1200ms': (r) => r.timings.duration < 1200,
    });
  });

  sleep(1);
}
