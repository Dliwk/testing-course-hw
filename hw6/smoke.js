import http from 'k6/http';
import { check } from 'k6';

export default function () {
  const response = http.get('http://127.0.0.1:3333/api/quotes');
  check(response, {
    'status 200': (r) => r.status === 200,
    'quotes is a non-empty array': (r) => {
      if (r.status !== 200) return false;
      const quotes = r.json('quotes');
      return Array.isArray(quotes) && quotes.length > 0;
    },
  });
}
