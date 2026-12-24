import http from 'k6/http';
import { check, sleep } from 'k6';

/**
 * k6 Smoke Test — Verifies baseline availability and latency under minimal load.
 * Never target production without written authorization.
 *
 * Run:
 *   BASE_URL=https://staging.example.com k6 run non_functional/load/k6_smoke.js
 */
export const options = {
  vus: 5,
  duration: '30s',
  thresholds: {
    http_req_failed: ['rate<0.01'],     // < 1% errors
    http_req_duration: ['p(95)<500'],   // 95% of requests under 500ms
    checks: ['rate>0.99'],              // > 99% assertion pass rate
  },
  tags: {
    test_type: 'smoke',
  },
};

const BASE_URL = (__ENV.BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const HEALTH_PATH = __ENV.HEALTH_PATH || '/api/v1/health';

export default function () {
  const res = http.get(`${BASE_URL}${HEALTH_PATH}`, {
    tags: { name: 'GET health' },
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });

  sleep(1);
}
