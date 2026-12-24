import http from 'k6/http';
import { check, sleep } from 'k6';

/**
 * k6 Soak (Endurance) Test — Detects memory leaks, connection pool exhaustion,
 * and latency drift over sustained moderate load.
 * WARNING: Run ONLY against isolated staging/perf environments.
 *
 * Run (default 30m soak, override SOAK_DURATION for 2h/4h/12h):
 *   BASE_URL=https://perf.example.com SOAK_DURATION=2h k6 run non_functional/load/k6_soak.js
 */
const BASE_URL = (__ENV.BASE_URL || 'http://127.0.0.1:8000').replace(/\/+$/, '');
const HEALTH_PATH = __ENV.HEALTH_PATH || '/api/v1/health';
const SOAK_VUS = Number(__ENV.SOAK_VUS || 30);
const SOAK_DURATION = __ENV.SOAK_DURATION || '30m';

export const options = {
  stages: [
    { duration: '2m', target: SOAK_VUS },          // Ramp up
    { duration: SOAK_DURATION, target: SOAK_VUS }, // Sustained endurance window
    { duration: '2m', target: 0 },                 // Ramp down
  ],
  thresholds: {
    http_req_failed: ['rate<0.005'],               // < 0.5% error budget
    http_req_duration: ['p(95)<600', 'p(99)<1200'],
    checks: ['rate>0.995'],
  },
  tags: {
    test_type: 'soak',
  },
};

export default function () {
  const res = http.get(`${BASE_URL}${HEALTH_PATH}`, {
    tags: { name: 'GET health' },
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
    'latency remains stable (< 1s)': (r) => r.timings.duration < 1000,
  });

  sleep(2);
}
