// 3D 공간 계산 모음. 화면(React)과 상관없는 순수 함수만 둔다.
import type { IssueData } from "./types";

export const FOCAL = 900; // 원근감: 작을수록 과장된다
export const GAP = 800; // 카드 사이의 깊이 간격

export type Vec3 = [number, number, number];
export type Point = {
  issue: number; // 몇 번째 이슈의 기사인지. -1이면 안 묶인 기사
  wait: number; // 로딩 때 출발을 조금씩 늦추는 값
  scattered: Vec3; // 로딩 시작: 흩어진 위치
  gathered: Vec3; // 로딩 끝: 이슈끼리 뭉친 위치
  home: Vec3; // 메인: 카드 주변 위치
};

export const clamp = (v: number, min: number, max: number) => Math.max(min, Math.min(max, v));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;
export const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

/** 기사 1건 = 점 1개. 시드를 고정해서 새로고침해도 배치가 같다. */
export function makePoints(data: IssueData): Point[] {
  let seed = 7;
  const rand = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const gauss = () => (rand() + rand() + rand() - 1.5) / 1.5;

  const grouped = data.issues.reduce((sum, issue) => sum + issue.count, 0);
  const groups = [
    ...data.issues.map((issue, i) => ({ count: issue.count, issue: i })),
    { count: Math.max(0, data.total - grouped), issue: -1 },
  ];

  return groups.flatMap((group, gi) => {
    // 구 표면에 이슈 중심을 고르게 놓는다
    const y = 1 - (2 * (gi + 0.5)) / groups.length;
    const r = Math.sqrt(1 - y * y);
    const theta = gi * 2.4;
    const center: Vec3 = [Math.cos(theta) * r * 250, y * 200, Math.sin(theta) * r * 250];
    const spread = 34 + Math.min(group.count, 120) * 0.45;
    const loose = group.issue < 0;

    return Array.from({ length: group.count }, (): Point => {
      const angle = rand() * Math.PI * 2;
      const dist = 230 + rand() * 330;
      return {
        issue: group.issue,
        wait: rand() * 0.6,
        scattered: [(rand() - 0.5) * 1100, (rand() - 0.5) * 800, (rand() - 0.5) * 1100],
        gathered: loose
          ? [(rand() - 0.5) * 600, (rand() - 0.5) * 500, (rand() - 0.5) * 600]
          : [center[0] + gauss() * spread, center[1] + gauss() * spread, center[2] + gauss() * spread],
        home: [
          Math.cos(angle) * dist,
          Math.sin(angle) * dist * 0.8,
          loose ? rand() * data.issues.length * GAP : group.issue * GAP + gauss() * 330,
        ],
      };
    });
  });
}

/** 회전하는 산점도 상자를 화면 좌표로 바꾼다. → [x, y, 크기] */
export function projectGlobe(p: Vec3, rotation: number, w: number, h: number): Vec3 {
  const c = Math.cos(rotation);
  const s = Math.sin(rotation);
  const scale = Math.min(w, h * 1.15) / 900;
  const x = p[0] * c - p[2] * s;
  const z = p[0] * s + p[2] * c;
  const y = p[1] * 0.95 - z * 0.22;
  const f = 1000 / (1000 + z);
  return [w / 2 + x * f * scale, h * 0.42 + y * f * scale, f * scale];
}
