import React, { useState as state, useEffect } from "react";
import { createRoot } from "react-dom/client";
import {
  ResponsiveContainer,
  ComposedChart,
  Line,
  Bar,
  Scatter,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ReferenceLine,
  Legend,
} from "recharts";
import "./style.css";
type Row = Record<string, any>;
type Race = {
  driver: string;
  team: string;
  lap_number: number;
  season: number;
  lap_time_sec: number;
  compound: string;
  tyre_life: number;
  stint_number: number;
  track_temp: number;
};
const pages = [
  "Overview",
  "Lap predictor",
  "Tyre intelligence",
  "Strategy",
  "Race analytics",
  "Model lab",
];
const red = "#ff494e",
  colors = [red, "#ffda52", "#eceff6", "#58d4cc"],
  rubber = ["SOFT", "MEDIUM", "HARD"];
const unique = (a: any[]) => Array.from(new Set(a)).sort();
const mean = (a: number[]) => a.reduce((p, q) => p + q, 0) / a.length;
const time = (v: number) =>
  Math.floor(v / 60) + ":" + (v % 60).toFixed(3).padStart(6, "0");
async function api(path: string, body?: unknown) {
  const r = await fetch(
    "/api/" + path,
    body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {},
  );
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw Error(
      typeof e.detail === "string"
        ? e.detail
        : e.detail?.[0]?.msg || "Service unavailable",
    );
  }
  return r.json();
}
function Field({
  title,
  v,
  set,
  options,
  min,
  max,
  optional = false,
  step = 1,
}: any) {
  return (
    <label>
      {title}
      {options ? (
        <select value={v} onChange={(e) => set(e.target.value)}>
          {options.map((s: any) => (
            <option key={s}>{s}</option>
          ))}
        </select>
      ) : (
        <input
          type="number"
          required={!optional}
          value={v}
          min={min}
          max={max}
          step={step}
          onChange={(e) => set(e.target.value)}
        />
      )}
    </label>
  );
}
function Plot({
  title,
  data,
  series,
  x = "lap",
  kind = "line",
  stops = [],
}: {
  title: string;
  data: Row[];
  series: string[];
  x?: string;
  kind?: string;
  stops?: number[];
}) {
  return (
    <section>
      <h3>{title}</h3>
      {!data.length ? (
        <p>No matching laps</p>
      ) : (
        <div style={{ height: 265 }}>
          <ResponsiveContainer>
            <ComposedChart
              data={data}
              margin={{ top: 12, right: 16, left: -14, bottom: 4 }}
            >
              <CartesianGrid vertical={false} stroke="#31333b" />
              <XAxis
                dataKey={x}
                type={kind === "scatter" ? "number" : "category"}
                domain={["auto", "auto"]}
                tick={{ fontSize: 10 }}
              />
              <YAxis
                domain={kind === "bar" ? [0, "auto"] : ["auto", "auto"]}
                width={62}
                tick={{ fontSize: 11 }}
                tickFormatter={(n) => Number(n.toFixed(2)).toString()}
              />
              <Tooltip
                contentStyle={{ background: "#16171b", borderColor: "#444" }}
                formatter={(v) => Number(v).toFixed(3)}
              />
              <Legend iconType="plainline" />
              {stops.map((s) => (
                <ReferenceLine
                  key={s}
                  x={s}
                  stroke="#aaa"
                  strokeDasharray="4 4"
                />
              ))}
              {series.map((s, i) =>
                kind === "bar" ? (
                  <Bar
                    key={s}
                    dataKey={s}
                    fill={colors[i]}
                    isAnimationActive={false}
                  />
                ) : kind === "scatter" ? (
                  <Scatter
                    key={s}
                    dataKey={s}
                    fill={colors[i]}
                    opacity={0.45}
                    isAnimationActive={false}
                  />
                ) : (
                  <Line
                    key={s}
                    dataKey={s}
                    stroke={colors[i]}
                    dot={false}
                    strokeWidth={2}
                    isAnimationActive={false}
                  />
                ),
              )}
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}
function Track({ points }: { points: number[][] }) {
  const [i, set] = state(0);
  const path = points.map(([x, y]) => [
    38 + (y + 5637) / 51,
    175 + (x + 3200) / 51 - (y + 5637) / 235,
  ]);
  return (
    <div className="track">
      <svg viewBox="0 0 620 240" aria-label="Jeddah circuit position trace">
        {["#090a0d", "#555965", red].map((c, k) => (
          <polygon
            key={c}
            points={path.join(" ")}
            stroke={c}
            strokeLinejoin="round"
            strokeWidth={[16, 10, 4][k]}
            fill="none"
          />
        ))}
        <circle
          cx={path[i][0]}
          cy={path[i][1]}
          r="7"
          fill="white"
          stroke={red}
          strokeWidth="3"
        />
      </svg>
      <div className="flex items-center gap-4">
        <small>VER / L30</small>
        <input
          type="range"
          aria-label="Trace sample"
          value={i}
          min="0"
          max={points.length - 1}
          onChange={(e) => set(+e.target.value)}
        />
        <small>
          {i + 1}/{points.length}
        </small>
      </div>
    </div>
  );
}
function Lab({ m, errors, d }: { m: Row; errors: Row[]; d: Race[] }) {
  const rows = m.results.filter((r: Row) => r.year === 2025);
  const e: Row[] = errors.map((a) => ({
    ...a,
    ...d.find(
      (l) =>
        l.driver === a.driver &&
        l.lap_number === a.lap_number &&
        l.season === 2025,
    ),
  }));
  function group(f: (r: Row) => string | number) {
    const map = new Map<any, number[]>();
    e.forEach((r) =>
      map.set(f(r), [...(map.get(f(r)) || []), Math.abs(r.error)]),
    );
    return Array.from(map, ([label, v]) => ({
      label,
      MAE: mean(v),
      count: v.length,
    })).sort((a, b) => (a.label > b.label ? 1 : -1));
  }
  return (
    <>
      <section>
        <h3>Expanding windows · seconds</h3>
        <p>
          Each column trains on all earlier seasons from 2021. Lowest eligible
          2024 RF MAE selected {m.best}. 2025 was previously inspected. Original
          uses within-lap weather. Persistence requires history.
        </p>
        <div className="overflow-auto">
          <table>
            <thead>
              <tr>
                {[
                  "Experiment",
                  "2022",
                  "2023",
                  "2024",
                  "2025",
                  "RMSE 25",
                  "R² 25",
                  "N 25",
                ].map((k) => (
                  <th key={k}>{k}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((r: Row) => (
                <tr
                  key={r.name}
                  style={{ color: r.name === m.best ? red : "" }}
                >
                  <td>{r.name}</td>
                  {[2022, 2023, 2024, 2025].map((year) => (
                    <td key={year}>
                      {m.results
                        .find((q: Row) => q.year === year && q.name === r.name)
                        .mae.toFixed(3)}
                    </td>
                  ))}
                  <td>{r.rmse.toFixed(3)}</td>
                  <td>{r.r2.toFixed(3)}</td>
                  <td>{r.n}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <div className="pair">
        <Plot
          title="2025 · actual (x) vs predicted (y) / s"
          data={e}
          series={["prediction"]}
          x="lap_time_sec"
          kind="scatter"
        />
        <Plot
          title="Residual counts · predicted − actual / s"
          data={group((r) => Math.round(r.error * 4) / 4)}
          series={["count"]}
          x="label"
          kind="bar"
        />
        <Plot
          title="MAE by tyre age · upper bound / laps"
          data={group((r) => 5 * Math.ceil(r.tyre_life / 5))}
          series={["MAE"]}
          x="label"
          kind="bar"
        />
        <Plot
          title="MAE by driver / s"
          data={group((r) => r.driver)}
          series={["MAE"]}
          x="label"
          kind="bar"
        />
      </div>
      <section>
        <h3>Permutation importance · increase in MAE / s</h3>
        {Object.entries(m.permutation as Record<string, number>)
          .sort((a, b) => b[1] - a[1])
          .map(([k, v]) => (
            <div className="importance" key={k}>
              {k}
              <meter
                min={0}
                max={Math.max(
                  ...Object.values(m.permutation as Record<string, number>),
                )}
                value={v}
              />
              {v.toFixed(4)}
            </div>
          ))}
        <p>
          Correlated pace features share signal. Dry Jeddah laps only. Extreme
          ages and soft tyres are sparse.
        </p>
      </section>
    </>
  );
}
function Plans({ ctx }: { ctx: Row }) {
  const [plans, set] = state([
    { stops: [22], compounds: ["MEDIUM", "HARD"] },
    { stops: [15, 35], compounds: ["MEDIUM", "HARD", "SOFT"] },
  ]);
  const [loss, L] = state("22"),
    [runs, R] = state<Row[]>([]),
    [msg, M] = state("");
  return (
    <>
      <form
        onChange={() => R([])}
        onSubmit={async (e) => {
          e.preventDefault();
          if (!Number.isFinite(ctx.track_temp)) {
            M("Enter a track temperature.");
            return;
          }
          M("Simulating…");
          try {
            R(
              await api("strategy/compare", {
                strategies: plans.map((p) => ({ ...ctx, ...p, loss: +loss })),
              }),
            );
            M("");
          } catch (e) {
            M(String(e));
          }
        }}
      >
        <Field
          title="Pit loss / s"
          v={loss}
          set={L}
          min={0}
          max={120}
          step={0.1}
        />
        <div className="pair">
          {plans.map((p, i) => {
            function edit(fn: (q: typeof p) => void) {
              const a = structuredClone(plans);
              fn(a[i]);
              set(a);
            }
            return (
              <section key={i}>
                <h3>Plan {"AB"[i]}</h3>
                <Field
                  title="Stops"
                  v={p.stops.length}
                  options={[1, 2]}
                  set={(n: string) =>
                    edit((q) => {
                      if (+n === 2) {
                        q.stops.push(38);
                        q.compounds.push("SOFT");
                      } else {
                        q.stops.pop();
                        q.compounds.pop();
                      }
                    })
                  }
                />
                {p.compounds.map((c, j) => (
                  <div className="flex gap-4" key={j}>
                    <Field
                      title={"Stint " + (j + 1)}
                      v={c}
                      options={rubber}
                      set={(v: string) => edit((q) => (q.compounds[j] = v))}
                    />
                    {j < p.stops.length && (
                      <Field
                        title="Pit after lap"
                        v={p.stops[j] || ""}
                        min={1}
                        max={49}
                        set={(v: string) => edit((q) => (q.stops[j] = +v))}
                      />
                    )}
                  </div>
                ))}
                {runs[i] && (
                  <>
                    <h2>{time(runs[i].total)}</h2>
                    <small>
                      ±{2 * p.stops.length} s if pit loss shifts by ±2 s per
                      stop
                    </small>
                    <p>
                      +
                      {(
                        runs[i].total - Math.min(...runs.map((r) => r.total))
                      ).toFixed(3)}{" "}
                      s
                    </p>
                    <div className="flex">
                      {p.compounds.map((c, j) => (
                        <b
                          key={j}
                          style={{
                            background: colors[rubber.indexOf(c)],
                            width:
                              ((p.stops[j] || 50) - (p.stops[j - 1] || 0)) * 2 +
                              "%",
                            color: "black",
                            textAlign: "center",
                          }}
                        >
                          {c[0]}
                        </b>
                      ))}
                    </div>
                  </>
                )}
              </section>
            );
          })}
        </div>
        <button className="action" disabled={msg === "Simulating…"}>
          Compare strategies →
        </button>{" "}
        {msg}
      </form>
      {runs.length > 0 && (
        <>
          <Plot
            title="Simulated pace / s · dashed lines mark stops, loss added to totals"
            series={["A", "B"]}
            stops={unique(plans.flatMap((p) => p.stops))}
            data={runs[0].pace.map((A: number, i: number) => ({
              lap: i + 1,
              A,
              B: runs[1].pace[i],
            }))}
          />
          <p>{unique(runs.flatMap((r) => r.warnings)).join(" ")}</p>
        </>
      )}
    </>
  );
}

function Dashboard({ all }: { all: any[] }) {
  const [d, m, points, errors] = all as [Race[], Row, number[][], Row[]];
  const [page, P] = state(0),
    [year, Y] = state("2025"),
    [driver, D] = state("VER"),
    [other, O] = state("NOR"),
    [temp, T] = state("36"),
    [compound, C] = state("MEDIUM"),
    [filter, F] = state("All"),
    [age, A] = state("10"),
    [lap, L] = state("15"),
    [stint, S] = state("1"),
    [prev, V] = state(""),
    [earlier, E] = state(""),
    [result, R] = state<Row>(),
    [msg, M] = state(""),
    [curve, U] = state<number[][]>([]),
    [teamMode, B] = state("Drivers");
  const race = d.filter((r) => r.season === +year),
    drivers = unique(race.map((r) => r.driver)),
    team = (s: string) => race.find((r) => r.driver === s)?.team || "";
  const ctx = { driver, team: team(driver), season: +year, track_temp: +temp };
  const score = m.results.find(
    (r: Row) => r.name === m.best && r.year === 2025,
  );
  const nav = (i: number) => {
    P(i);
    F("All");
    M("");
    R(undefined);
    window.scrollTo(0, 0);
  };
  useEffect(() => {
    if (page !== 2) return;
    let active = true;
    U([]);
    M("");
    if (temp && lap && stint)
      api("curves?lap=" + lap + "&stint=" + stint, ctx)
        .then((a) => {
          if (active) U(a);
        })
        .catch((e) => {
          if (active) M(String(e));
        });
    return () => {
      active = false;
    };
  }, [page, year, driver, temp, lap, stint]);
  const filtered = race.filter(
    (r) => page === 0 || filter === "All" || r.compound === filter,
  );
  const byTeam = page === 4 && teamMode === "Teams";
  const names = unique([driver, other].map((s) => (byTeam ? team(s) : s)));
  const series = Array.from({ length: 50 }, (_, j) => {
    const row: Row = { lap: j + 1 };
    for (const s of names) {
      const hits = filtered.filter(
        (r) => r.lap_number === j + 1 && (byTeam ? r.team : r.driver) === s,
      );
      if (hits.length) row[s] = mean(hits.map((r) => r.lap_time_sec));
    }
    return row;
  });
  const selected = filtered.filter((r) => r.driver === driver);
  const fields = (
    <>
      <Field title="Lap" v={lap} set={L} min={1} max={50} />
      <Field title="Stint" v={stint} set={S} min={1} max={5} />
    </>
  );
  return (
    <>
      <header>
        <div className="wrap flex justify-between items-center">
          <strong>
            <i />
            F1 <span>PITWALL</span>
          </strong>
          <small>
            <em /> MODEL READY
          </small>
        </div>
        <nav className="wrap">
          {pages.map((s, i) => (
            <button
              className={page === i ? "active" : ""}
              key={s}
              onClick={() => nav(i)}
            >
              {s}
            </button>
          ))}
        </nav>
      </header>
      <main className="wrap">
        <div className="eyebrow">
          SAUDI ARABIAN GP &nbsp; / &nbsp; RACE INTELLIGENCE
        </div>
        {page === 0 ? (
          <>
            <article>
              <div>
                <h1>
                  Jeddah Corniche
                  <br />
                  Circuit<span>.</span>
                </h1>
                <p>
                  Explore five seasons of green-flag race pace. Forecast the
                  next lap or compare pit windows over 50 laps.
                </p>
                <button className="action" onClick={() => nav(1)}>
                  Predict a lap ↗
                </button>
                <button className="secondary" onClick={() => nav(3)}>
                  Simulate strategy
                </button>
              </div>
              <Track points={points} />
            </article>
            <div className="stats">
              {[
                ["Clean laps", d.length.toLocaleString("en-US")],
                ["Drivers", unique(d.map((r) => r.driver)).length],
                ["2025 MAE", score.mae.toFixed(3) + " s"],
                ["2025 R²", score.r2.toFixed(3)],
              ].map(([k, v]) => (
                <section key={k}>
                  <small>{k}</small>
                  <h2>{v}</h2>
                </section>
              ))}
            </div>
          </>
        ) : (
          <h1>{pages[page]}</h1>
        )}
        {page !== 5 && (
          <div
            className="filters"
            onChange={() => {
              R(undefined);
              M("");
            }}
          >
            <Field
              title="Season"
              v={year}
              options={unique(d.map((r) => r.season))}
              set={(v: string) => {
                Y(v);
                const a = unique(
                  d.filter((r) => r.season === +v).map((r) => r.driver),
                );
                D("VER");
                O(a.includes("NOR") ? "NOR" : a[0]);
              }}
            />
            <Field title="Driver" v={driver} options={drivers} set={D} />
            {page === 1 ? (
              <Field
                title="Team"
                v={ctx.team}
                options={unique(race.map((r) => r.team))}
                set={(v: string) => D(race.find((r) => r.team === v)!.driver)}
              />
            ) : (
              <label>
                Team<b>{ctx.team}</b>
              </label>
            )}
            {[0, 2, 4].includes(page) && (
              <Field title="Compare with" v={other} options={drivers} set={O} />
            )}
            {[1, 2, 3].includes(page) && (
              <Field
                title="Track °C"
                v={temp}
                set={T}
                step={0.1}
                min={0}
                max={70}
              />
            )}
            {[2, 4].includes(page) && (
              <Field
                title="Compound"
                v={filter}
                set={F}
                options={["All", ...rubber]}
              />
            )}
            {page === 4 && (
              <Field
                title="Compare"
                v={teamMode}
                set={B}
                options={["Drivers", "Teams"]}
              />
            )}
            {page === 2 && fields}
          </div>
        )}
        {page === 1 && (
          <div className="pair">
            <section>
              <h3>Next clean lap</h3>
              <form
                onChange={() => {
                  R(undefined);
                  M("");
                }}
                onSubmit={async (e) => {
                  e.preventDefault();
                  M("Predicting…");
                  try {
                    if (!temp) throw Error("Enter track temperature");
                    R(
                      await api("predict", {
                        ...ctx,
                        compound,
                        lap_number: +lap,
                        stint_number: +stint,
                        tyre_life: +age,
                        previous_lap_time: prev ? +prev : null,
                        earlier: earlier.trim()
                          ? earlier.trim().split(/[, ]+/).map(Number)
                          : [],
                      }),
                    );
                    M("");
                  } catch (e) {
                    M(String(e));
                  }
                }}
              >
                <div className="filters">
                  {fields}
                  <Field
                    title="Compound"
                    v={compound}
                    set={C}
                    options={rubber}
                  />
                  <Field title="Tyre age" v={age} set={A} min={1} max={80} />
                  <Field
                    title="Previous lap / s"
                    optional
                    v={prev}
                    set={V}
                    min={70}
                    max={180}
                    step={0.001}
                  />
                </div>
                <label>
                  Earlier laps / s · optional
                  <input
                    value={earlier}
                    placeholder="Oldest first, comma separated"
                    onChange={(e) => E(e.target.value)}
                  />
                </label>
                <p>
                  Use consecutive clean laps from this stint only. Clear history
                  after a gap.
                </p>
                <button className="action" disabled={msg === "Predicting…"}>
                  Predict lap →
                </button>
              </form>
            </section>
            <section>
              <small>
                {year} / {driver} / L{lap} / {compound} / AGE {age}
              </small>
              {result ? (
                <>
                  <h1>{time(result.seconds)}</h1>
                  <h3>{result.seconds.toFixed(3)} s · expected pace</h3>
                  <p>
                    Estimated 90% range{" "}
                    {result.interval
                      .map((v: number) => v.toFixed(2))
                      .join(" – ")}{" "}
                    s. Historical coverage {(100 * score.coverage).toFixed(1)}%
                    overall. Less reliable without history.
                  </p>
                  {result.warnings.map((w: string) => (
                    <p className="warn" key={w}>
                      {w}
                    </p>
                  ))}
                </>
              ) : (
                <p>Enter your race conditions to estimate the next lap.</p>
              )}
              <p>
                {driver} season average ·{" "}
                {mean(selected.map((r) => r.lap_time_sec)).toFixed(3)} s across{" "}
                {selected.length} clean laps. For context only.
              </p>
            </section>
          </div>
        )}
        {msg && <p role="alert">{msg}</p>}
        {page === 3 &&
          (temp ? (
            <Plans key={JSON.stringify(ctx)} ctx={ctx} />
          ) : (
            <p>Enter a track temperature.</p>
          ))}
        {page === 2 && (
          <>
            <p>
              Fixed lap, driver, stint and temperature. Age sweeps include
              unsupported combinations. These estimates reflect associations,
              with no causal interpretation or calibrated curve intervals. The
              simulation forest's 2024 absolute error was within{" "}
              {m.width.Baseline.toFixed(2)} s on about 90% of clean laps. Its
              2025 coverage was{" "}
              {(
                100 *
                m.results.find(
                  (r: Row) => r.year === 2025 && r.name === "Baseline",
                ).coverage
              ).toFixed(1)}
              %. Sparse ages may fare worse.
            </p>
            <div className="pair">
              <Plot
                title="Estimated pace by tyre age / s"
                series={rubber}
                data={curve.map(([SOFT, MEDIUM, HARD], j) => ({
                  lap: j + 1,
                  SOFT,
                  MEDIUM,
                  HARD,
                }))}
              />
              <Plot
                title={driver + " · observed age vs lap time / s"}
                series={rubber}
                kind="scatter"
                data={selected.map((r) => ({
                  lap: r.tyre_life,
                  [r.compound]: r.lap_time_sec,
                }))}
              />
            </div>
            <Plot
              title="Trailing three clean laps / s · resets at gaps"
              series={names}
              data={series.map((r, i) => {
                const a: Row = { lap: r.lap };
                for (const s of names) {
                  const b = series
                    .slice(Math.max(0, i - 2), i + 1)
                    .map((q) => q[s]);
                  if (b.length === 3 && b.every(Boolean)) a[s] = mean(b);
                }
                return a;
              })}
            />
          </>
        )}
        {[0, 4].includes(page) && (
          <Plot
            title={year + " / Race pace · seconds per lap"}
            data={series}
            series={names}
          />
        )}
        {[2, 4].includes(page) && (
          <section>
            <h3>Observed stints · clean laps only</h3>
            <div className="overflow-auto">
              <table>
                <thead>
                  <tr>
                    {[
                      "Driver",
                      "Team",
                      "Stint",
                      "Tyre",
                      "Laps",
                      "Mean / s",
                    ].map((k) => (
                      <th key={k}>{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {unique(
                    filtered
                      .filter((r) =>
                        byTeam
                          ? names.includes(r.team)
                          : names.includes(r.driver),
                      )
                      .map((r) => r.driver + " " + r.stint_number),
                  ).map((k) => {
                    const b = filtered.filter(
                        (r) => r.driver + " " + r.stint_number === k,
                      ),
                      r = b[0];
                    return (
                      <tr key={k}>
                        <td>{r.driver}</td>
                        <td>{r.team}</td>
                        <td>{r.stint_number}</td>
                        <td
                          style={{ color: colors[rubber.indexOf(r.compound)] }}
                        >
                          {r.compound}
                        </td>
                        <td>{b.length}</td>
                        <td>{mean(b.map((x) => x.lap_time_sec)).toFixed(3)}</td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </section>
        )}
        {page === 5 && (
          <>
            <Plot
              title="Validation MAE / s · all 2024 laps"
              data={m.results
                .filter((r: Row) => r.year === 2024 && r.name !== "Persistence")
                .map((r: Row) => ({ model: r.name, MAE: r.mae }))}
              series={["MAE"]}
              kind="bar"
              x="model"
            />
            <Lab m={m} errors={errors} d={d} />
          </>
        )}
        <footer>
          FASTF1 &nbsp; / &nbsp; 2021–2025 &nbsp; · &nbsp; HISTORICAL DATA
          &nbsp; / &nbsp; {m.best.toUpperCase()} RF
        </footer>
      </main>
    </>
  );
}
function App() {
  const [data, set] = state<any[]>(),
    [err, E] = state("");
  useEffect(() => {
    Promise.all(
      ["race-data", "model/metrics", "circuit", "model/errors"].map((k) =>
        api(k),
      ),
    )
      .then(set)
      .catch((e) => E(String(e)));
  }, []);
  return data ? (
    <Dashboard all={data} />
  ) : (
    <main className="wrap">
      {err ? (
        <>
          {err} <button onClick={() => location.reload()}>Retry</button>
        </>
      ) : (
        "Loading race archive…"
      )}
    </main>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
