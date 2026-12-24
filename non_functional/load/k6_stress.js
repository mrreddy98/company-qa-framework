import http from 'k6/http';
import { check, sleep } from 'k6';

/**
 * k6 Stress Test — Finds breaking point and verifies graceful degradation & recovery.
 * WARNING: Run ONLY against isolated staging/perf environments.
 *
 * Run:
 *   BASE_URL=https://perf.example.com k6 run non_functional/load/k6_stress.js
 */
const BASE_URL = (__ENV.BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const HEALTH_PATH = __ENV.HEALTH_PATH || '/api/v1/health';
const BASE_VUS = Number(__ENV.BASE_VUS || 50);

export const options = {
  stages: [
    { duration: '2m', target: BASE_VUS },       // Normal load
    { duration: '3m', target: BASE_VUS * 2 },   // 2x peak
    { duration: '3m', target: BASE_VUS * 4 },   // 4x surge (breaking point probe)
    { duration: '2m', target: BASE_VUS * 4 },   // Hold under stress
    { duration: '3m', target: 0 },              // Recovery observation
  ],
  thresholds: {
    // Allow slightly higher latency during stress while guarding against catastrophic failure
    http_req_failed: ['rate<0.05'],
    http_req_duration: ['p(95)<2000'],
  },
  tags: {
    test_type: 'stress',
  },
};

export default function () {
  const res = http.get(`${BASE_URL}${HEALTH_PATH}`, {
    tags: { name: 'GET health' },
  });

  check(res, {
    'not a 5xx server crash': (r) => r.status < 500,
    'status is 200 or 429 rate-limited': (r) => r.status === 200 || r.status === 429,
  });

  sleep(0.5);
}
