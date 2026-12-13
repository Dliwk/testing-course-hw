import http from 'k6/http';
import { check, fail } from 'k6';
import exec from 'k6/execution';

const base = 'http://127.0.0.1:3333';
const rates = [20, 60, 120, 240, 480];
const stageSeconds = 24;

function scenario(name, share) {
  const target = (rps) => (rps * share) / 2;
  return {
    executor: 'ramping-arrival-rate',
    exec: name,
    startRate: target(rates[0]),
    timeUnit: '1s',
    preAllocatedVUs: 40,
    maxVUs: 250,
    stages: rates.flatMap((rps) => [
      { duration: '2s', target: target(rps) },
      { duration: '22s', target: target(rps) },
    ]),
  };
}

export const options = {
  scenarios: {
    reads: scenario('read', 0.8),
    writes: scenario('write', 0.2),
  },
  thresholds: {
    http_req_duration: ['p(95)<150', 'p(99)<300'],
    http_req_failed: ['rate<0.01'],
    checks: ['rate>0.99'],
  },
};

function send(method, path, status, valid, payload, token) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = `Token ${token}`;
  const tags = { name: `${method} ${path}`, step: 'setup' };
  if (!path.startsWith('/api/users')) {
    const elapsed = (Date.now() - exec.scenario.startTime) / 1000;
    const index = Math.min(rates.length - 1, Math.floor(elapsed / stageSeconds));
    tags.step = String(index + 1);
  }
  const response = http.request(
    method, base + path, payload === undefined ? null : JSON.stringify(payload),
    { headers, tags, timeout: '5s' },
  );
  let body;
  if (response.status === status) {
    try {
      body = response.json();
    } catch {
      body = undefined;
    }
  }
  const ok = check(response, {
    [`${tags.name} status ${status}`]: (r) => r.status === status,
    [`${tags.name} valid JSON`]: () => body != null && valid(body),
  }, tags);
  return ok ? body : undefined;
}

function integer(min, max) {
  return min + Math.floor(Math.random() * (max - min + 1));
}

export function setup() {
  const credentials = { username: `hw6-${Date.now()}`, password: 'LocalPizzaTest2026!' };
  const user = send('POST', '/api/users', 201, (body) => body.username === credentials.username, credentials);
  if (!user) fail('Registration failed');
  const login = send('POST', '/api/users/token/login', 200, (body) => typeof body.token === 'string' && body.token.length > 0, credentials);
  if (!login) fail('Login failed');
  return { token: login.token };
}

export function read({ token }) {
  send('GET', '/api/quotes', 200, (body) => Array.isArray(body.quotes) && body.quotes.length > 0);
  send('GET', '/api/ratings', 200, (body) =>
    Array.isArray(body.ratings) && body.ratings.every((rating) =>
      Number.isInteger(rating.id) && Number.isInteger(rating.pizza_id) &&
      Number.isInteger(rating.stars) && rating.stars >= 1 && rating.stars <= 5,
    ), undefined, token);
}

export function write({ token }) {
  const pizza = send('POST', '/api/pizza', 200, (body) =>
    Number.isInteger(body.pizza?.id) && body.pizza.id > 0, {
    maxCaloriesPerSlice: integer(400, 1200),
    mustBeVegetarian: Math.random() < 0.5,
    minNumberOfToppings: 2,
    maxNumberOfToppings: integer(2, 6),
  }, token);
  if (!pizza) return;

  const rating = { pizza_id: pizza.pizza.id, stars: integer(1, 5) };
  send('POST', '/api/ratings', 201, (body) =>
    Number.isInteger(body.id) && body.pizza_id === rating.pizza_id &&
    body.stars === rating.stars, rating, token);
}
