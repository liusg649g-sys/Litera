import http from 'k6/http';
import { check, sleep } from 'k6';
import { Counter, Rate, Trend } from 'k6/metrics';

const origin = __ENV.BENCH_ORIGIN || 'http://127.0.0.1:18086';
const rowCount = 50;
const requests = new Counter('document_list_requests');
const failures = new Rate('document_list_errors');
const duration = new Trend('document_list_duration', true);

export const options = {
    vus: 20,
    duration: '60s',
    thresholds: {
        document_list_requests: ['count>0'],
        document_list_errors: ['rate==0'],
    },
};

export function setup() {
    if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(origin)) {
        throw new Error('BENCH_ORIGIN must point to the loopback benchmark service');
    }
    if (!__ENV.BENCH_EMAIL || !__ENV.BENCH_ACCOUNT_PASSWORD) {
        throw new Error('Set the dedicated benchmark account credentials');
    }
    const login = http.post(`${origin}/api/v1/auth/login`, JSON.stringify({
        email: __ENV.BENCH_EMAIL,
        password: __ENV.BENCH_ACCOUNT_PASSWORD,
    }), {
        headers: { Origin: origin, 'Content-Type': 'application/json' },
        redirects: 0,
    });
    const session = login.cookies.litera_session?.[0]?.value;
    if (login.status !== 200 || !session) {
        throw new Error(`Benchmark login failed (HTTP ${login.status})`);
    }
    return { session };
}

export default function ({ session }) {
    const response = http.get(`${origin}/api/v1/documents?pageSize=${rowCount}`, {
        cookies: { litera_session: session },
        redirects: 0,
        timeout: '10s',
    });
    let actualRows;
    if (response.status === 200) {
        try {
            actualRows = response.json('items')?.length;
        } catch {
            actualRows = undefined;
        }
    }
    const passed = check(response, {
        'list returns HTTP 200': (result) => result.status === 200,
        'list returns the expected rows': () => actualRows === rowCount,
    });
    requests.add(1);
    failures.add(!passed);
    duration.add(response.timings.duration);
    sleep(0.1);
}

export function handleSummary(data) {
    // k6's legacy summary export includes setup data with the session cookie.
    const metrics = Object.fromEntries(Object.entries(data.metrics).map(([name, metric]) => [
        name,
        { ...metric.values, ...(metric.thresholds ? { thresholds: metric.thresholds } : {}) },
    ]));
    const evidence = { metrics, root_group: data.root_group };
    const requests = metrics.document_list_requests;
    const latency = metrics.document_list_duration;
    const errors = metrics.document_list_errors;
    const stdout = requests && latency && errors
        ? `Document list: ${requests.count} requests, ${requests.rate.toFixed(2)} req/s, `
            + `P95=${latency['p(95)'].toFixed(2)} ms, errors=${(100 * errors.rate).toFixed(2)}%\n`
        : 'Document list: no measurements\n';
    const outputs = { stdout };
    if (__ENV.BENCH_SUMMARY_PATH) {
        outputs[__ENV.BENCH_SUMMARY_PATH] = `${JSON.stringify(evidence, null, 2)}\n`;
    }
    return outputs;
}
