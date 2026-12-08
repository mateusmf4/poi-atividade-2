import http from 'k6/http';
import { check } from 'k6';

const PICO = Number(__ENV.PICO ?? 20);
const PLATO = __ENV.PLATO ?? "2m";
const URL = __ENV.URL;

export const options = {
  scenarios: {
    rampa: {
      executor: 'ramping-arrival-rate',
      startRate: 2,
      timeUnit: '1s',
      preAllocatedVUs: 50,
      maxVUs: 300,
      stages: [
        { target: 5, duration: '20s' },    // baseline: abaixo do alvo, 1 réplica
        { target: PICO, duration: '20s' }, // sobe
        { target: PICO, duration: PLATO }, // sustenta
        { target: 2,  duration: '10s' },   // queda
        { target: 2,  duration: '2m' },    // observa o scale down
      ],
    },
  },
};

export default function () {
  const r = http.get(`http://${URL}`);
  check(r, { 'status 200': (res) => res.status === 200 });
}
