"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import IssueCard from "./IssueCard";
import styles from "./IssueSpace.module.css";
import { FOCAL, GAP, clamp, ease, makePoints, mix, projectGlobe, type Vec3 } from "@/lib/space";
import { findNearestIssue } from "@/lib/search";
import type { IssueData } from "@/lib/types";

const LOADING = { gather: 2.4, leave: 3.3, show: 3.9, end: 4.9 }; // 초
const HEADER = 72;

export default function IssueSpace({ data }: { data: IssueData }) {
  const { issues, total } = data;
  const last = issues.length - 1;
  const firstHidden = issues.findIndex((issue) => issue.hidden);
  const mainCount = firstHidden < 0 ? issues.length : firstHidden;
  const points = useMemo(() => makePoints(data), [data]);

  const [loading, setLoading] = useState(true);
  const [active, setActive] = useState(0);
  const [open, setOpen] = useState(false);
  const [message, setMessage] = useState("스크롤하면 다음 이슈로 들어가요");

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const stageRef = useRef<HTMLElement>(null);
  const footerRef = useRef<HTMLElement>(null);
  const counterRef = useRef<HTMLSpanElement>(null);
  const cardRefs = useRef<(HTMLElement | null)[]>([]);
  const searchTurn = useRef(0);
  // 매 프레임 바뀌는 값은 state 대신 ref에 둔다 (다시 그리기 방지)
  const view = useRef({ cam: 0, target: 0, started: 0, done: false, still: false, dragged: false });

  const go = useCallback((index: number) => {
    const v = view.current;
    v.target = clamp(index, 0, last);
    if (v.still) v.cam = v.target;
  }, [last]);
  const step = useCallback((d: number) => go(Math.round(view.current.target) + d), [go]);

  const finishLoading = () => {
    view.current.done = true;
    setLoading(false);
  };
  const replay = () => {
    const v = view.current;
    v.cam = v.target = 0;
    setOpen(false);
    if (v.still) return;
    v.started = performance.now();
    v.done = false;
    setLoading(true);
  };

  // ── 그리기 ──
  useEffect(() => {
    const canvas = canvasRef.current!;
    const stage = stageRef.current!;
    const g = canvas.getContext("2d")!;
    const cards = cardRefs.current as HTMLElement[];
    const v = view.current;
    const css = getComputedStyle(document.documentElement);
    const accent = css.getPropertyValue("--accent");
    const pale = "#dcdad4";

    let w = 0, h = 0, side = 0, lean = 0, rise = 0, midY = 0, floor = 0;
    let shown = -1;
    let visible = false;
    let raf = 0;
    const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
    const size = cards.map(() => ({ w: 0, h: 0 }));

    const measure = () => {
      w = innerWidth;
      h = innerHeight;
      const ratio = Math.min(devicePixelRatio || 1, 2);
      canvas.width = w * ratio;
      canvas.height = h * ratio;
      g.setTransform(ratio, 0, 0, ratio, 0, 0);
      cards.forEach((card, i) => (size[i] = { w: card.offsetWidth, h: card.offsetHeight }));
      floor = h - footerRef.current!.offsetHeight - 8;
      midY = HEADER + (floor - HEADER) * 0.6;
      rise = h * 0.46;
      // 앞 카드는 한쪽으로, 다음 카드는 반대쪽에 보이도록 좌우로 벌린다
      lean = clamp(w / 2 - size[0].w / 2 - 24, 0, 230);
      side = (Math.min(w * 0.3, 380) / (FOCAL / (FOCAL + GAP)) + lean) / 2;
      stage.style.setProperty("--room", `${floor - HEADER}px`);
    };

    const cardX = (i: number) => (i % 2 ? side : -side);
    const camX = () => {
      const i = Math.floor(v.cam);
      const f = v.cam - i;
      const at = (n: number) => cardX(n) + (n % 2 ? -lean : lean);
      return mix(at(i), at(i + 1), f * f * (3 - 2 * f));
    };
    /** 공간 좌표 → [화면 x, 화면 y, 크기, 카메라와의 거리] */
    const project = (x: number, y: number, z: number, cx: number) => {
      const depth = z - v.cam * GAP;
      if (depth < -FOCAL * 0.8) return null;
      const s = FOCAL / (FOCAL + depth);
      return [
        w / 2 + (x - cx) * s + mouse.sx * 90 * (s - 1),
        midY + (y + v.cam * rise) * s + mouse.sy * 50 * (s - 1),
        s,
        depth,
      ] as const;
    };

    const drawBox = (rotation: number, alpha: number) => {
      const b = 330;
      const corner = (n: number) =>
        projectGlobe([n & 1 ? b : -b, n & 2 ? b * 0.8 : -b * 0.8, n & 4 ? b : -b], rotation, w, h);
      g.globalAlpha = alpha;
      g.strokeStyle = pale;
      g.beginPath();
      for (let i = 0; i < 8; i++)
        for (const bit of [1, 2, 4])
          if (!(i & bit)) {
            const p = corner(i), q = corner(i | bit);
            g.moveTo(p[0], p[1]);
            g.lineTo(q[0], q[1]);
          }
      g.stroke();
    };

    const frame = (now: number) => {
      const t = v.done ? 99 : (now - v.started) / 1000;
      const leave = ease(clamp((t - LOADING.leave) / (LOADING.end - LOADING.leave), 0, 1));
      const rotation = v.done ? 0 : t * 0.45;

      if (!v.done) {
        if (counterRef.current) {
          const n = Math.round(total * clamp(t / LOADING.gather, 0, 1));
          counterRef.current.textContent =
            `기사 ${n}건` + (t > LOADING.gather ? `, 이슈 ${mainCount}개를 찾았어요` : "");
        }
        if (t < LOADING.show) visible = false;
        else if (!visible) { visible = true; setLoading(false); }
        if (t > LOADING.end) v.done = true;
      }

      v.cam += (v.target - v.cam) * (v.still ? 1 : 0.085);
      mouse.sx += (mouse.x - mouse.sx) * 0.06;
      mouse.sy += (mouse.y - mouse.sy) * 0.06;
      const current = clamp(Math.round(v.cam), 0, last);
      if (current !== shown) {
        shown = current;
        setActive(current);
        setOpen(false);
      }

      const cx = camX();
      g.clearRect(0, 0, w, h);
      if (leave < 1) drawBox(rotation, 0.2 * (1 - leave));

      for (const p of points) {
        const m = leave > 0 ? project(p.home[0], p.home[1] - (p.home[2] / GAP) * rise, p.home[2], cx) : null;
        let x = 0, y = 0, s = 0, alpha = 0;
        let hot = p.issue === current;
        if (m) {
          [x, y, s] = m;
          alpha = clamp(1 - m[3] / (GAP * 6), 0.12, 0.95) * (m[3] < 0 ? clamp(1 + m[3] / (FOCAL * 0.7), 0, 1) : 1);
        }
        if (leave < 1) {
          const e = ease(clamp((t - 0.5 - p.wait) / 1.7, 0, 1));
          const at = [0, 1, 2].map((i) => mix(p.scattered[i], p.gathered[i], e)) as Vec3;
          const q = projectGlobe(at, rotation, w, h);
          const early = 0.35 + 0.5 * e;
          if (m) {
            x = mix(q[0], x, leave); y = mix(q[1], y, leave); s = mix(q[2], s, leave);
            alpha = mix(early, alpha, leave);
          } else {
            [x, y, s] = q;
            alpha = early * (1 - leave);
          }
          hot = p.issue === 0 && e > 0.6;
        }
        if (alpha <= 0) continue;
        g.globalAlpha = alpha;
        g.fillStyle = hot ? accent : pale;
        g.beginPath();
        g.arc(x, y, clamp(2.6 * s, 0.7, 9), 0, Math.PI * 2);
        g.fill();
      }
      g.globalAlpha = 1;

      cards.forEach((card, i) => {
        const p = project(cardX(i), -i * rise, i * GAP, cx);
        const alpha = !p ? 0 : p[3] < 0 ? clamp(1 + p[3] / 420, 0, 1) : clamp(5.4 - p[3] / GAP, 0, 1);
        card.style.visibility = alpha < 0.02 ? "hidden" : "";
        if (!p || alpha < 0.02) return;
        // 앞 카드가 펼쳐져 길어지면 헤더와 검색창 사이에 들어오게 밀어준다
        const half = size[i].h / 2;
        const fit = clamp(p[1], HEADER + half, Math.max(HEADER + half, floor - half));
        const y = mix(p[1], fit, clamp(1 - Math.abs(i - v.cam), 0, 1));
        card.style.opacity = String(alpha);
        card.style.zIndex = String(100 - i);
        card.style.pointerEvents = p[3] < -200 ? "none" : "";
        card.style.transform = `translate(${p[0] - size[i].w / 2}px, ${y - half}px) scale(${p[2]})`;
        // 멀수록 배경색 안개가 짙어진다
        card.style.setProperty("--fog", String(clamp(p[3] / GAP, 0, 1) * 0.45 + clamp(p[3] / GAP - 1, 0, 4) * 0.12));
      });
      raf = requestAnimationFrame(frame);
    };

    const onMouse = (e: PointerEvent) => {
      if (e.pointerType !== "mouse") return;
      mouse.x = e.clientX / w - 0.5;
      mouse.y = e.clientY / h - 0.5;
    };

    const observer = new ResizeObserver(measure);
    cards.forEach((card) => observer.observe(card));
    observer.observe(footerRef.current!);
    addEventListener("resize", measure);
    addEventListener("pointermove", onMouse);

    measure();
    v.still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    v.started = performance.now();
    v.done = v.still;
    if (v.still) setLoading(false);
    raf = requestAnimationFrame(frame);

    return () => {
      cancelAnimationFrame(raf);
      observer.disconnect();
      removeEventListener("resize", measure);
      removeEventListener("pointermove", onMouse);
    };
  }, [points, total, last, mainCount]);

  // ── 조작: 휠, 드래그, 방향키 ──
  useEffect(() => {
    const stage = stageRef.current!;
    const v = view.current;
    let idle: ReturnType<typeof setTimeout>;
    let drag: { y: number; from: number } | null = null;

    /** 화면이 낮아 기사 목록이 스크롤될 때는 목록 스크롤을 우선한다 */
    const inScrollableList = (target: EventTarget | null) => {
      const list = (target as Element | null)?.closest?.("ul");
      return !!list && list.scrollHeight > list.clientHeight + 1;
    };
    const onWheel = (e: WheelEvent) => {
      if (inScrollableList(e.target)) return;
      e.preventDefault();
      go(v.target + clamp(e.deltaY, -120, 120) * 0.0045);
      clearTimeout(idle);
      idle = setTimeout(() => go(Math.round(v.target)), 170);
    };
    const onDown = (e: PointerEvent) => {
      v.dragged = false;
      if (!inScrollableList(e.target)) drag = { y: e.clientY, from: v.target };
    };
    const onMove = (e: PointerEvent) => {
      if (!drag) return;
      const d = drag.y - e.clientY;
      if (Math.abs(d) > 8) v.dragged = true;
      if (v.dragged) go(drag.from + d / 260);
    };
    const onUp = () => {
      if (drag && v.dragged) go(Math.round(v.target));
      drag = null;
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement) return;
      if (e.key === "Escape") return setOpen(false);
      const d = { ArrowDown: 1, ArrowRight: 1, PageDown: 1, ArrowUp: -1, ArrowLeft: -1, PageUp: -1 }[e.key];
      if (!d) return;
      e.preventDefault();
      step(d);
    };

    stage.addEventListener("wheel", onWheel, { passive: false });
    stage.addEventListener("pointerdown", onDown);
    addEventListener("pointermove", onMove);
    addEventListener("pointerup", onUp);
    addEventListener("pointercancel", onUp);
    addEventListener("keydown", onKey);
    return () => {
      clearTimeout(idle);
      stage.removeEventListener("wheel", onWheel);
      stage.removeEventListener("pointerdown", onDown);
      removeEventListener("pointermove", onMove);
      removeEventListener("pointerup", onUp);
      removeEventListener("pointercancel", onUp);
      removeEventListener("keydown", onKey);
    };
  }, [go, step]);

  const search = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const query = String(new FormData(e.currentTarget).get("q") ?? "").trim();
    if (!query) return;
    const turn = ++searchTurn.current;
    setMessage("가까운 이슈를 찾고 있어요");
    const found = await findNearestIssue(query, issues);
    if (turn !== searchTurn.current) return; // 그사이 새로 검색했으면 예전 결과는 버린다
    if (found < 0) return setMessage("가까운 이슈가 없어요. 다른 표현으로 써보세요");
    setMessage(`가장 가까운 이슈는 '${issues[found].title}'`);
    go(found);
  };

  return (
    <div className={styles.root} data-loading={loading}>
      <canvas ref={canvasRef} className={styles.canvas} aria-hidden="true" />

      <main
        ref={stageRef}
        className={styles.stage}
        inert={loading}
        aria-label="중요도 순 이슈"
        // 드래그 끝에 링크나 버튼이 눌리는 것을 막는다
        onClickCapture={(e) => {
          // detail이 0이면 키보드로 누른 것이라 막지 않는다
          if (!view.current.dragged || e.detail === 0) return;
          e.preventDefault();
          e.stopPropagation();
        }}
      >
        {issues.map((issue, i) => (
          <article
            key={issue.id}
            ref={(el) => { cardRefs.current[i] = el; }}
            className={styles.slot}
            data-active={i === active}
            onClick={i === active ? undefined : () => go(i)}
          >
            <IssueCard
              issue={issue}
              total={total}
              active={i === active}
              open={i === active && open}
              onToggle={() => setOpen((o) => !o)}
            />
          </article>
        ))}
      </main>

      <header className={styles.header} inert={loading}>
        <h1>이슈줍줍</h1>
        <p>기사 {total}건에서 이슈 {mainCount}개{data.sample && " (예시 데이터)"}</p>
        {firstHidden >= 0 && (
          <button className={styles.pill} onClick={() => go(firstHidden)}>숨은 이슈</button>
        )}
        <button className={styles.pill} onClick={replay}>새로 줍기</button>
      </header>

      <div className={styles.loader} inert={!loading}>
        <strong>흩어진 뉴스를 줍는 중</strong>
        <span ref={counterRef}>기사 0건</span>
        <button className={styles.pill} onClick={finishLoading}>건너뛰기</button>
      </div>

      <footer ref={footerRef} className={styles.footer} inert={loading}>
        <p role="status">{message}</p>
        <form onSubmit={search}>
          <input id="q" name="q" autoComplete="off" aria-label="문장으로 가까운 이슈 찾기" placeholder="예: 폭설 때문에 출근길이 늦었어" />
          <button>찾기</button>
        </form>
        <nav aria-label="이슈 이동">
          <button className={styles.pill} onClick={() => step(-1)} disabled={active === 0} aria-label="앞 이슈">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src="/icons/down.svg" width={16} height={16} alt="" data-up />
          </button>
          <span>{active + 1} / {issues.length}</span>
          <button className={styles.pill} onClick={() => step(1)} disabled={active === last} aria-label="다음 이슈">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src="/icons/down.svg" width={16} height={16} alt="" />
          </button>
        </nav>
      </footer>
    </div>
  );
}
